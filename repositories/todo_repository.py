try:
    from bson import ObjectId
except ImportError:
    ObjectId = lambda x: x

from datetime import datetime, timezone, date

MILESTONES = [
    "",
    "Slice 1: Local Ingestion & Parsing (Dec 7-19, 2026)",
    "Slice 2: ADK Agents & Vector Field Mapping (Jan 4-24, 2027)",
    "Slice 3: 3-Panel Studio & SafeLLM Security (Jan 25-Feb 21, 2027)",
    "Slice 4: Auto-Healing, Hardening & Submission ready (Feb 22-Mar 16, 2027)",
    "Slice 5: Pitch deck and demo artifacts compilation"
]

MILESTONE_ORDER = {m: i for i, m in enumerate(MILESTONES)}
STATUS_SORT_ORDER = {"In Progress": 0, "Planned": 1, "Completed": 2}

class TodoRepositoryV4:
    """
    Enhanced Repository with Automated Milestone Dependency Validation,
    Strict Status Sorting (In Progress -> Planned -> Completed), and
    Outdated Task Detection & Highlighting.
    """
    def __init__(self, collection=None):
        if collection is not None:
            self.collection = collection
        else:
            from utils.db_config import db_config
            self.collection = db_config.get_database()["tasks_v4"]

    def _parse_id(self, task_id: str):
        try:
            return ObjectId(task_id)
        except Exception:
            return task_id

    def create_task(
        self,
        title: str,
        category: str,
        assignees: list[str],
        priority: str,
        due_date: date,
        milestone: str = MILESTONES[0],
        prerequisite_task_ids: list[str] = None,
        scope_type: str = "Must-Have (Demo MVP)",
        is_blocker: bool = False,
        blocking_notes: str = "",
        context_notes: str = "",
        demo_checklist_item: str = ""
    ) -> str:
        doc = {
            "title": title,
            "category": category,
            "milestone": milestone,
            "prerequisite_task_ids": prerequisite_task_ids or [],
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

    def is_task_outdated(self, task: dict, target_date: date = None) -> bool:
        if task.get("status") == "Completed":
            return False
        due_date_str = task.get("due_date")
        if not due_date_str:
            return False
        if target_date is None:
            target_date = date.today()
        try:
            if isinstance(due_date_str, str):
                d_obj = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            else:
                d_obj = due_date_str
            return d_obj < target_date
        except Exception:
            return False

    def get_filtered_tasks(
        self,
        assignee_filter=None,
        category_filter=None,
        milestone_filter=None,
        priority_filter=None,
        status_filter=None,
        scope_filter=None,
        blocker_only=False,
        target_date: date = None
    ) -> list[dict]:
        query = {}
        if assignee_filter:
            query["assignees"] = {"$in": assignee_filter}
        if category_filter and category_filter != "All":
            query["category"] = category_filter
        if milestone_filter and milestone_filter != "All":
            query["milestone"] = milestone_filter
        if priority_filter and priority_filter != "All":
            query["priority"] = priority_filter
        if status_filter and status_filter != "All":
            query["status"] = status_filter
        if scope_filter and scope_filter != "All":
            query["scope_type"] = scope_filter
        if blocker_only:
            query["is_blocker"] = True

        raw_tasks = list(self.collection.find(query))
        for task in raw_tasks:
            task["_id"] = str(task["_id"])

        # Strict sorting:
        # 1. Status lifecycle: In Progress (0) -> Planned (1) -> Completed (2)
        # 2. Outdated status: Outdated (0) -> On-time (1)
        # 3. Blocker status: Blocker (0) -> Normal (1)
        # 4. Due date ascending
        def sort_key(t):
            status_rank = STATUS_SORT_ORDER.get(t.get("status", "Planned"), 1)
            outdated_rank = 0 if self.is_task_outdated(t, target_date) else 1
            blocker_rank = 0 if t.get("is_blocker") else 1
            due_str = t.get("due_date", "9999-99-99")
            return (status_rank, outdated_rank, blocker_rank, due_str)

        raw_tasks.sort(key=sort_key)
        return raw_tasks

    def get_task_by_id(self, task_id: str) -> dict | None:
        try:
            task = self.collection.find_one({"_id": self._parse_id(task_id)})
            if task:
                task["_id"] = str(task["_id"])
            return task
        except Exception:
            return None

    def check_task_dependencies(self, task_id: str) -> tuple[bool, list[str]]:
        task = self.get_task_by_id(task_id)
        if not task:
            return True, []

        unmet_reasons = []

        # 1. Direct Task Prerequisite Checks
        prereq_ids = task.get("prerequisite_task_ids", [])
        for pid in prereq_ids:
            ptask = self.get_task_by_id(pid)
            if ptask and ptask.get("status") != "Completed":
                unmet_reasons.append(f"Prerequisite Task '{ptask['title']}' (`{ptask.get('milestone', 'Prior Slice')}`) is {ptask.get('status')}.")

        # 2. Automated Sequential Milestone Check
        current_milestone = task.get("milestone", MILESTONES[0])
        current_idx = MILESTONE_ORDER.get(current_milestone, 0)

        if current_idx > 0:
            prior_milestone = MILESTONES[current_idx - 1]
            prior_must_haves = self.get_filtered_tasks(milestone_filter=prior_milestone, scope_filter="Must-Have (Demo MVP)")
            incomplete_priors = [t for t in prior_must_haves if t.get("status") != "Completed"]
            if incomplete_priors:
                unmet_reasons.append(f"Milestone Dependency: {len(incomplete_priors)} Must-Have task(s) in `{prior_milestone}` remain incomplete.")

        is_satisfied = len(unmet_reasons) == 0
        return is_satisfied, unmet_reasons

    def update_task_status(self, task_id: str, new_status: str) -> tuple[bool, str]:
        if new_status in ["In Progress", "Completed"]:
            satisfied, reasons = self.check_task_dependencies(task_id)
            if not satisfied:
                return False, f"Cannot transition status: {reasons[0]}"

        self.collection.update_one(
            {"_id": self._parse_id(task_id)},
            {"$set": {"status": new_status, "updated_at": datetime.now(timezone.utc)}}
        )
        return True, "Status updated successfully."

    def update_task_full(self, task_id: str, data: dict) -> tuple[bool, str]:
        new_status = data.get("status", "Planned")
        if new_status in ["In Progress", "Completed"]:
            satisfied, reasons = self.check_task_dependencies(task_id)
            if not satisfied:
                return False, f"Validation Failed: {reasons[0]}"

        self.collection.update_one(
            {"_id": self._parse_id(task_id)},
            {"$set": {
                "title": data.get("title"),
                "category": data.get("category"),
                "milestone": data.get("milestone", MILESTONES[0]),
                "prerequisite_task_ids": data.get("prerequisite_task_ids", []),
                "scope_type": data.get("scope_type", "Must-Have (Demo MVP)"),
                "assignees": data.get("assignees", []),
                "priority": data.get("priority"),
                "status": new_status,
                "due_date": data.get("due_date"),
                "is_blocker": data.get("is_blocker", False),
                "blocking_notes": data.get("blocking_notes", ""),
                "context_notes": data.get("context_notes", ""),
                "demo_checklist_item": data.get("demo_checklist_item", ""),
                "updated_at": datetime.now(timezone.utc)
            }}
        )
        return True, "Task updated successfully."

    def delete_task(self, task_id: str):
        self.collection.delete_one({"_id": self._parse_id(task_id)})