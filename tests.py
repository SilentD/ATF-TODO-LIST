import unittest
from unittest.mock import MagicMock, patch
from datetime import date, datetime, timezone
import sys
import importlib.util

# 1. Provide mock for bson.ObjectId if pymongo/bson is not installed in test environment
class MockObjectId:
    def __init__(self, oid_str=None):
        self.oid_str = str(oid_str) if oid_str else "507f1f77bcf86cd799439011"
    def __str__(self):
        return self.oid_str
    def __eq__(self, other):
        return str(self) == str(other)
    def __repr__(self):
        return f"ObjectId('{self.oid_str}')"

try:
    from bson import ObjectId
except ModuleNotFoundError:
    ObjectId = MockObjectId
    mock_bson = MagicMock()
    mock_bson.ObjectId = ObjectId
    sys.modules['bson'] = mock_bson

# 2. Provide mock for pymongo and streamlit if not installed in local environment
if 'pymongo' not in sys.modules:
    sys.modules['pymongo'] = MagicMock()
if 'streamlit' not in sys.modules:
    sys.modules['streamlit'] = MagicMock()

# Safely import todo_repository-v2
sys.modules['db_config'] = MagicMock()

try:
    # Try loading todo_repository-v2.py explicitly if present
    spec = importlib.util.spec_from_file_location("todo_repository", "/workspace/artifacts/todo_repository-v2.py")
    todo_repo_module = importlib.util.module_from_spec(spec)
    sys.modules["todo_repository"] = todo_repo_module
    spec.loader.exec_module(todo_repo_module)
except Exception:
    import repositories.todo_repository as todo_repo_module

TodoRepository = todo_repo_module.TodoRepository


class TestTodoRepository(unittest.TestCase):
    """
    Unit test suite for TodoRepository CRUD operations and query filters.
    Uses unittest.mock to mock MongoDB client and collection operations.
    """

    def setUp(self):
        # Patch db_config in todo_repository module
        self.mock_db = MagicMock()
        self.mock_collection = MagicMock()
        self.mock_db.__getitem__.return_value = self.mock_collection

        patcher = patch.object(todo_repo_module.db_config, 'get_database', return_value=self.mock_db)
        self.addCleanup(patcher.stop)
        patcher.start()

        # Instantiate repository
        self.repo = TodoRepository()
        # Override collection explicitly to ensure mock isolation
        self.repo.collection = self.mock_collection

    def test_create_task_defaults(self):
        """Test task creation with default scope, blocker status, and notes."""
        self.mock_collection.insert_one.return_value.inserted_id = MockObjectId("507f1f77bcf86cd799439011")

        inserted_id = self.repo.create_task(
            title="Implement safe parser",
            category="AI Agents",
            assignees=["Final Year CS"],
            priority="High",
            due_date=date(2026, 12, 1)
        )

        self.assertEqual(inserted_id, "507f1f77bcf86cd799439011")
        self.mock_collection.insert_one.assert_called_once()
        doc = self.mock_collection.insert_one.call_args[0][0]

        self.assertEqual(doc["title"], "Implement safe parser")
        self.assertEqual(doc["category"], "AI Agents")
        self.assertEqual(doc["scope_type"], "Must-Have (Demo MVP)")
        self.assertEqual(doc["assignees"], ["Final Year CS"])
        self.assertEqual(doc["priority"], "High")
        self.assertEqual(doc["status"], "Planned")
        self.assertEqual(doc["due_date"], "2026-12-01")
        self.assertFalse(doc["is_blocker"])
        self.assertEqual(doc["blocking_notes"], "")

    def test_create_task_custom_blocker(self):
        """Test task creation with custom blocker notes and scope."""
        self.mock_collection.insert_one.return_value.inserted_id = MockObjectId("507f1f77bcf86cd799439022")

        inserted_id = self.repo.create_task(
            title="Setup Mongo URI Secret",
            category="Database",
            assignees=["Honors EE"],
            priority="Critical",
            due_date="2026-11-30",
            scope_type="Nice-to-Have (Post-Demo)",
            is_blocker=True,
            blocking_notes="Waiting on Cloud access credentials",
            context_notes="See st.secrets docs",
            demo_checklist_item="Cloud Connection Test"
        )

        self.assertEqual(inserted_id, "507f1f77bcf86cd799439022")
        doc = self.mock_collection.insert_one.call_args[0][0]
        self.assertTrue(doc["is_blocker"])
        self.assertEqual(doc["blocking_notes"], "Waiting on Cloud access credentials")
        self.assertEqual(doc["scope_type"], "Nice-to-Have (Post-Demo)")

    def test_get_filtered_tasks_all_defaults(self):
        """Test querying all tasks without active filters."""
        fake_doc = {
            "_id": MockObjectId("507f1f77bcf86cd799439011"),
            "title": "Task 1",
            "status": "Planned",
            "is_blocker": False
        }
        self.mock_collection.find.return_value.sort.return_value = [fake_doc]

        results = self.repo.get_filtered_tasks()

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["_id"], "507f1f77bcf86cd799439011")
        self.mock_collection.find.assert_called_once_with({})

    def test_get_filtered_tasks_with_filters(self):
        """Test query construction when filters (assignee, category, status, blocker) are applied."""
        self.mock_collection.find.return_value.sort.return_value = []

        self.repo.get_filtered_tasks(
            assignee_filter=["Final Year CS"],
            category_filter="AI Agents",
            priority_filter="Critical",
            status_filter="In Progress",
            scope_filter="Must-Have (Demo MVP)",
            blocker_only=True
        )

        expected_query = {
            "assignees": {"$in": ["Final Year CS"]},
            "category": "AI Agents",
            "priority": "Critical",
            "status": "In Progress",
            "scope_type": "Must-Have (Demo MVP)",
            "is_blocker": True
        }
        self.mock_collection.find.assert_called_once_with(expected_query)

    def test_get_task_by_id_success(self):
        """Test getting a single task by valid ObjectId string."""
        fake_str_id = "507f1f77bcf86cd799439033"
        fake_doc = {"_id": MockObjectId(fake_str_id), "title": "Existing Task"}
        self.mock_collection.find_one.return_value = fake_doc

        task = self.repo.get_task_by_id(fake_str_id)

        self.assertIsNotNone(task)
        self.assertEqual(task["_id"], fake_str_id)
        self.assertEqual(task["title"], "Existing Task")

    def test_get_task_by_id_invalid_id(self):
        """Test handling of invalid ObjectId string gracefully."""
        self.mock_collection.find_one.side_effect = Exception("Invalid BSON ID")

        task = self.repo.get_task_by_id("invalid-object-id-123")
        self.assertIsNone(task)

    def test_update_task_status(self):
        """Test updating task status lifecycle stage."""
        fake_str_id = "507f1f77bcf86cd799439011"
        self.repo.update_task_status(fake_str_id, "Completed")

        self.mock_collection.update_one.assert_called_once()
        call_args = self.mock_collection.update_one.call_args
        filter_dict = call_args[0][0]
        update_dict = call_args[0][1]

        self.assertEqual(filter_dict["_id"], ObjectId(fake_str_id))
        self.assertEqual(update_dict["$set"]["status"], "Completed")
        self.assertIn("updated_at", update_dict["$set"])

    def test_update_task_full(self):
        """Test full task detail update from edit modal."""
        fake_str_id = "507f1f77bcf86cd799439044"
        update_payload = {
            "title": "Updated Title",
            "category": "UI/UX",
            "scope_type": "Must-Have (Demo MVP)",
            "assignees": ["Junior CS"],
            "priority": "High",
            "status": "In Progress",
            "due_date": "2026-12-10",
            "is_blocker": False,
            "blocking_notes": "",
            "context_notes": "Updated context",
            "demo_checklist_item": "Verified UI layout"
        }

        self.repo.update_task_full(fake_str_id, update_payload)

        self.mock_collection.update_one.assert_called_once()
        update_set = self.mock_collection.update_one.call_args[0][1]["$set"]
        self.assertEqual(update_set["title"], "Updated Title")
        self.assertEqual(update_set["category"], "UI/UX")
        self.assertEqual(update_set["status"], "In Progress")

    def test_delete_task(self):
        """Test task deletion by ObjectId string."""
        fake_str_id = "507f1f77bcf86cd799439055"
        self.repo.delete_task(fake_str_id)

        self.mock_collection.delete_one.assert_called_once_with({"_id": ObjectId(fake_str_id)})


if __name__ == '__main__':
    unittest.main()