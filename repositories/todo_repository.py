from bson import ObjectId
from datetime import datetime, timezone, date
from utils.db_config import db_config

class TodoRepository:
    """
    Repository pattern isolating MongoDB BSON operations from Streamlit UI logic.
    Supports multi-assignee tracking, 3-stage status lifecycle, modal detail updates,
    and multi-field query filtering.
    """
    def __init__(self):
        self.collection = db_config.get_database()["tasks"]

    def create_task(
        self,
        title: str,
        category: str,
        assignees: list[str],
        priority: str,
        due_date: date,
        scope_type: str = "Must-Have (Demo MVP)",
        is_blocker: bool = False,
        blocking_notes: str = "",
        context_notes: str = "",
        demo_checklist_item: str = ""
    ) -> str:
        doc = {
            "title": title,
            "category": category,
            "scope_type": scope_type,
            "assignees": assignees,
            "priority": priority,
            "status": "Planned",
            "due_date": due_date.isoformat() if isinstance(due_date, date) else due_date,
            "is_blocker": is_blocker,
            "blocking_notes": blocking_notes,
            "context_notes": context_notes,
            "demo_checklist_item": demo_checklist_item,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }
        result = self.collection.insert_one(doc)
        return str(result.inserted_id)

    def get_filtered_tasks(
        self,
        assignee_filter=None,
        category_filter=None,
        priority_filter=None,
        status_filter=None,
        scope_filter=None,
        blocker_only=False
    ) -> list[dict]:
        query = {}
        
        if assignee_filter:
            query["assignees"] = {"$in": assignee_filter}
        if category_filter and category_filter != "All":
            query["category"] = category_filter
        if priority_filter and priority_filter != "All":
            query["priority"] = priority_filter
        if status_filter and status_filter != "All":
            query["status"] = status_filter
        if scope_filter and scope_filter != "All":
            query["scope_type"] = scope_filter
        if blocker_only:
            query["is_blocker"] = True

        tasks = list(self.collection.find(query).sort([("is_blocker", -1), ("due_date", 1), ("created_at", -1)]))
        for task in tasks:
            task["_id"] = str(task["_id"])
        return tasks

    def get_task_by_id(self, task_id: str) -> dict | None:
        try:
            task = self.collection.find_one({"_id": ObjectId(task_id)})
            if task:
                task["_id"] = str(task["_id"])
            return task
        except Exception:
            return None

    def update_task_status(self, task_id: str, new_status: str):
        self.collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"status": new_status, "updated_at": datetime.now(timezone.utc)}}
        )

    def update_task_full(self, task_id: str, data: dict):
        self.collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {
                "title": data.get("title"),
                "category": data.get("category"),
                "scope_type": data.get("scope_type", "Must-Have (Demo MVP)"),
                "assignees": data.get("assignees", []),
                "priority": data.get("priority"),
                "status": data.get("status"),
                "due_date": data.get("due_date"),
                "is_blocker": data.get("is_blocker", False),
                "blocking_notes": data.get("blocking_notes", ""),
                "context_notes": data.get("context_notes", ""),
                "demo_checklist_item": data.get("demo_checklist_item", ""),
                "updated_at": datetime.now(timezone.utc)
            }}
        )

    def delete_task(self, task_id: str):
        self.collection.delete_one({"_id": ObjectId(task_id)})