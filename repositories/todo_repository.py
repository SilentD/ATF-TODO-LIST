try:
    from bson import ObjectId
except ImportError:
    ObjectId = lambda x: x

from datetime import datetime, timezone, date
from utils.db_config import db_config

DEFAULT_MILESTONES_V8 = [
    {
        "key": "Slice 0",
        "name": "Slice 0: ATF Compliance & Team Eligibility",
        "dates": "Dec 1-6, 2026",
        "color": "#009688",
        "deliverables": [
            "Proof of African Student/Graduate Eligibility & ID Verification",
            "Official Team Registration (The Problem Crushers - 5 Roles)",
            "Public GitHub Repository & License Setup (MIT/Apache 2.0)",
            "Official ATF Challenge Portal Proposal Submission"
        ],
        "test_gate_title": "M0-TEST: ATF Compliance, Identity & Portal Verification Suite",
        "test_lead": "Ntiyiso & Loveness"
    },
    {
        "key": "Slice 1",
        "name": "Slice 1: Local Ingestion & Parsing Baseline",
        "dates": "Dec 7-19, 2026",
        "color": "#4CAF50",
        "deliverables": [
            "Native Text Check & PyMuPDF Extraction Script",
            "NetworkX DAG Graph Validator (Cycle & Orphan Check)",
            "MongoDB Atlas Cluster & Motor Async Connector",
            "Streamlit 3-Panel Workspace Layout"
        ],
        "test_gate_title": "M1-TEST: Ingestion & Graph Validation Pytest Suite",
        "test_lead": "Ntiyiso & Loveness"
    },
    {
        "key": "Slice 2",
        "name": "Slice 2: ADK Multi-Agent Logic & Vector RAG",
        "dates": "Jan 4-24, 2027",
        "color": "#2196F3",
        "deliverables": [
            "Document Extraction Agent (Gemini 2.5 Pro Schema Extraction)",
            "Workflow Parsing Agent (SOP Narrative to Valid JSON DAG)",
            "MongoDB $vectorSearch Index (768-dim Embeddings)",
            "Standard Data Dictionary Specification & Field Mapping"
        ],
        "test_gate_title": "M2-TEST: Agent Schema & Vector RAG Pytest Suite",
        "test_lead": "Ntiyiso & Loveness"
    },
    {
        "key": "Slice 3",
        "name": "Slice 3: Review Canvas & SafeLLM Security",
        "dates": "Jan 25-Feb 21, 2027",
        "color": "#FF9800",
        "deliverables": [
            "Human-in-the-Loop Review Canvas (Confidence Highlighting)",
            "Discard Reason Taxonomy & Logging Engine",
            "SafeLLM Dual-Gate Proxy (PII Tokenization & Injection Guard)",
            "Studio Assistant Agent (Chat Steering & JSON Diff)"
        ],
        "test_gate_title": "M3-TEST: Review Canvas & SafeLLM Security Pytest Suite",
        "test_lead": "Ntiyiso & Loveness"
    },
    {
        "key": "Slice 4",
        "name": "Slice 4: Auto-Healing, UAT & Final Submission",
        "dates": "Feb 22-Mar 19, 2027",
        "color": "#9C27B0",
        "deliverables": [
            "Pydantic v2 Agent Self-Correction & Auto-Healing Retries",
            "End-to-End System UAT (Micro-F1 & Graph Ratio Benchmarks)",
            "Backup Pitch Video (3-5 min) & Slide Deck Finalization"
        ],
        "test_gate_title": "M4-TEST: System Integration, Healing & UAT Validation Suite",
        "test_lead": "Ntiyiso & Loveness"
    }
]

DEFAULT_TASKS_V8 = [
    # Slice 0: ATF Compliance
    {
        "title": "Verify Proof of African Student/Graduate Eligibility & ID Documentation",
        "category": "Admin/Pitch",
        "milestone": "Slice 0: ATF Compliance & Team Eligibility",
        "assignees": ["Ledwaba (Team Lead / Mgmt Eng)"],
        "priority": "Critical",
        "status": "Completed",
        "due_date": "2026-12-05",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Complete Team Registration & Role Declarations (The Problem Crushers)",
        "category": "Admin/Pitch",
        "milestone": "Slice 0: ATF Compliance & Team Eligibility",
        "assignees": ["Ledwaba (Team Lead / Mgmt Eng)"],
        "priority": "Critical",
        "status": "Completed",
        "due_date": "2026-12-05",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Provision Team GitHub Repository & Open Source License (MIT/Apache 2.0)",
        "category": "Security",
        "milestone": "Slice 0: ATF Compliance & Team Eligibility",
        "assignees": ["Dumisani (Co-Lead / Core Dev Lead)", "Shivendra (EE Postgraduate)"],
        "priority": "High",
        "status": "Completed",
        "due_date": "2026-12-06",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Complete Official ATF Challenge Portal Proposal Submission",
        "category": "Admin/Pitch",
        "milestone": "Slice 0: ATF Compliance & Team Eligibility",
        "assignees": ["Ledwaba (Team Lead / Mgmt Eng)", "Dumisani (Co-Lead / Core Dev Lead)"],
        "priority": "Critical",
        "status": "Completed",
        "due_date": "2026-12-06",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "M0-TEST: ATF Compliance, Identity & Portal Verification Suite",
        "category": "QA & Testing",
        "milestone": "Slice 0: ATF Compliance & Team Eligibility",
        "assignees": ["Ntiyiso (CS Postgrad / Testing Lead)", "Loveness (Junior CS / Testing Co-Lead)"],
        "priority": "Critical",
        "status": "Completed",
        "due_date": "2026-12-06",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": True
    },
    # Slice 1: Ingestion & Baseline
    {
        "title": "Task 1: Build Native Text Check & PyMuPDF Extraction Script",
        "category": "AI Agents",
        "milestone": "Slice 1: Local Ingestion & Parsing Baseline",
        "assignees": ["Dumisani (Co-Lead / Core Dev Lead)"],
        "priority": "High",
        "status": "In Progress",
        "due_date": "2026-12-12",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 2: Build Deterministic NetworkX DAG Validator",
        "category": "AI Agents",
        "milestone": "Slice 1: Local Ingestion & Parsing Baseline",
        "assignees": ["Ntiyiso (CS Postgrad / Testing Lead)"],
        "priority": "High",
        "status": "In Progress",
        "due_date": "2026-12-15",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 3: Provision MongoDB Atlas Cluster & Motor Async Driver",
        "category": "Database",
        "milestone": "Slice 1: Local Ingestion & Parsing Baseline",
        "assignees": ["Shivendra (EE Postgraduate)"],
        "priority": "High",
        "status": "In Progress",
        "due_date": "2026-12-17",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 4: Construct Streamlit 3-Panel Workspace Layout",
        "category": "UI/UX",
        "milestone": "Slice 1: Local Ingestion & Parsing Baseline",
        "assignees": ["Loveness (Junior CS / Testing Co-Lead)", "Ledwaba (Team Lead / Mgmt Eng)"],
        "priority": "High",
        "status": "In Progress",
        "due_date": "2026-12-18",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "M1-TEST: Ingestion & Graph Validation Pytest Suite",
        "category": "QA & Testing",
        "milestone": "Slice 1: Local Ingestion & Parsing Baseline",
        "assignees": ["Ntiyiso (CS Postgrad / Testing Lead)", "Loveness (Junior CS / Testing Co-Lead)"],
        "priority": "Critical",
        "status": "Planned",
        "due_date": "2026-12-19",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": True
    },
    # Slice 2: ADK Multi-Agent & RAG
    {
        "title": "Task 5: Implement Document Extraction Agent (Gemini 2.5 Pro)",
        "category": "AI Agents",
        "milestone": "Slice 2: ADK Multi-Agent Logic & Vector RAG",
        "assignees": ["Dumisani (Co-Lead / Core Dev Lead)"],
        "priority": "Critical",
        "status": "Planned",
        "due_date": "2027-01-10",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 6: Implement Workflow Parsing Agent (SOP Narrative to Valid DAG)",
        "category": "AI Agents",
        "milestone": "Slice 2: ADK Multi-Agent Logic & Vector RAG",
        "assignees": ["Ntiyiso (CS Postgrad / Testing Lead)"],
        "priority": "Critical",
        "status": "Planned",
        "due_date": "2027-01-15",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 7: Configure MongoDB $vectorSearch Index (768-dim Embeddings)",
        "category": "Database",
        "milestone": "Slice 2: ADK Multi-Agent Logic & Vector RAG",
        "assignees": ["Shivendra (EE Postgraduate)"],
        "priority": "High",
        "status": "Planned",
        "due_date": "2027-01-18",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 8: Define Enterprise Data Dictionary JSON Specification",
        "category": "Admin/Pitch",
        "milestone": "Slice 2: ADK Multi-Agent Logic & Vector RAG",
        "assignees": ["Ledwaba (Team Lead / Mgmt Eng)"],
        "priority": "Medium",
        "status": "Planned",
        "due_date": "2027-01-20",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "M2-TEST: Agent Schema & Vector RAG Pytest Suite",
        "category": "QA & Testing",
        "milestone": "Slice 2: ADK Multi-Agent Logic & Vector RAG",
        "assignees": ["Ntiyiso (CS Postgrad / Testing Lead)", "Loveness (Junior CS / Testing Co-Lead)"],
        "priority": "Critical",
        "status": "Planned",
        "due_date": "2027-01-24",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": True
    },
    # Slice 3: Review Canvas & Security
    {
        "title": "Task 9: Build Human-in-the-Loop Review & Edit Canvas UI",
        "category": "UI/UX",
        "milestone": "Slice 3: Review Canvas & SafeLLM Security",
        "assignees": ["Loveness (Junior CS / Testing Co-Lead)"],
        "priority": "High",
        "status": "Planned",
        "due_date": "2027-02-05",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 10: Implement Discard Reason Taxonomy & Feedback Logger",
        "category": "Admin/Pitch",
        "milestone": "Slice 3: Review Canvas & SafeLLM Security",
        "assignees": ["Ledwaba (Team Lead / Mgmt Eng)"],
        "priority": "Medium",
        "status": "Planned",
        "due_date": "2027-02-10",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 11: Implement SafeLLM Dual-Gate Proxy & PII Masking Engine",
        "category": "Security",
        "milestone": "Slice 3: Review Canvas & SafeLLM Security",
        "assignees": ["Shivendra (EE Postgraduate)"],
        "priority": "Critical",
        "status": "Planned",
        "due_date": "2027-02-15",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 12: Implement Studio Assistant Agent & Chat Context Chips",
        "category": "AI Agents",
        "milestone": "Slice 3: Review Canvas & SafeLLM Security",
        "assignees": ["Dumisani (Co-Lead / Core Dev Lead)", "Loveness (Junior CS / Testing Co-Lead)"],
        "priority": "High",
        "status": "Planned",
        "due_date": "2027-02-18",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "M3-TEST: Review Canvas & SafeLLM Security Pytest Suite",
        "category": "QA & Testing",
        "milestone": "Slice 3: Review Canvas & SafeLLM Security",
        "assignees": ["Ntiyiso (CS Postgrad / Testing Lead)", "Loveness (Junior CS / Testing Co-Lead)"],
        "priority": "Critical",
        "status": "Planned",
        "due_date": "2027-02-21",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": True
    },
    # Slice 4: Auto-Healing, UAT & Submission
    {
        "title": "Task 13: Implement Pydantic v2 Auto-Healing Retry Loops",
        "category": "AI Agents",
        "milestone": "Slice 4: Auto-Healing, UAT & Final Submission",
        "assignees": ["Dumisani (Co-Lead / Core Dev Lead)", "Ntiyiso (CS Postgrad / Testing Lead)"],
        "priority": "High",
        "status": "Planned",
        "due_date": "2027-03-01",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 14: Conduct End-to-End System User Acceptance Testing (UAT)",
        "category": "QA & Testing",
        "milestone": "Slice 4: Auto-Healing, UAT & Final Submission",
        "assignees": [
            "Ledwaba (Team Lead / Mgmt Eng)",
            "Dumisani (Co-Lead / Core Dev Lead)",
            "Shivendra (EE Postgraduate)",
            "Ntiyiso (CS Postgrad / Testing Lead)",
            "Loveness (Junior CS / Testing Co-Lead)"
        ],
        "priority": "Critical",
        "status": "Planned",
        "due_date": "2027-03-10",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "Task 15: Record Backup Video (3-5 min) & Finalize Pitch Deck",
        "category": "Admin/Pitch",
        "milestone": "Slice 4: Auto-Healing, UAT & Final Submission",
        "assignees": ["Ledwaba (Team Lead / Mgmt Eng)"],
        "priority": "High",
        "status": "Planned",
        "due_date": "2027-03-15",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": False
    },
    {
        "title": "M4-TEST: System Integration, Healing & UAT Validation Suite",
        "category": "QA & Testing",
        "milestone": "Slice 4: Auto-Healing, UAT & Final Submission",
        "assignees": ["Ntiyiso (CS Postgrad / Testing Lead)", "Loveness (Junior CS / Testing Co-Lead)"],
        "priority": "Critical",
        "status": "Planned",
        "due_date": "2027-03-19",
        "scope_type": "Must-Have (Demo MVP)",
        "is_blocker": False,
        "is_test_gate": True
    }
]

STATUS_SORT_ORDER = {
    "In Progress": 0,
    "Planned": 1,
    "Completed": 2
}

class TodoRepositoryV8:
    def __init__(self):
        self.db = db_config.get_database()
        self.collection = self.db["tasks_v8"]
        self.milestone_collection = self.db["milestones_v8"]
        self._ensure_default_milestones()
        self._ensure_default_tasks()

    def _parse_id(self, task_id: str):
        try:
            return ObjectId(task_id)
        except Exception:
            return task_id

    def _ensure_default_milestones(self):
        if self.milestone_collection.count_documents({}) == 0:
            for m in DEFAULT_MILESTONES_V8:
                doc = dict(m)
                doc["updated_at"] = datetime.now(timezone.utc)
                self.milestone_collection.insert_one(doc)

    def _ensure_default_tasks(self):
        if self.collection.count_documents({}) == 0:
            for t in DEFAULT_TASKS_V8:
                doc = dict(t)
                doc["created_at"] = datetime.now(timezone.utc)
                doc["updated_at"] = datetime.now(timezone.utc)
                self.collection.insert_one(doc)

    def get_milestone_configs(self) -> list[dict]:
        configs = list(self.milestone_collection.find())
        if not configs:
            return DEFAULT_MILESTONES_V8
        for c in configs:
            c["_id"] = str(c["_id"])
        return configs

    def add_milestone_config(self, key: str, name: str, dates: str, deliverables: list[str], test_gate_title: str, color: str = "#2196F3"):
        doc = {
            "key": key,
            "name": name,
            "dates": dates,
            "deliverables": deliverables,
            "test_gate_title": test_gate_title,
            "test_lead": "Ntiyiso & Loveness",
            "color": color,
            "updated_at": datetime.now(timezone.utc)
        }
        self.milestone_collection.update_one(
            {"$or": [{"key": key}, {"name": name}]},
            {"$set": doc},
            upsert=True
        )
    def update_milestone_configs(self, milestone_id: str, data: dict) -> tuple[bool, str]:
        new_status = data.get("status", "Planned")
        if new_status in ["In Progress", "Completed"]:
            satisfied, reasons = self.check_task_dependencies(task_id)
            if not satisfied:
                return False, f"Validation Failed: {reasons[0]}"

        configs = self.get_milestone_configs()
        default_m = configs[0]["name"] if configs else ""

        self.collection.update_one(
            {"_id": self._parse_id(task_id)},
            {"$set": {
                "title": data.get("title"),
                "category": data.get("category"),
                "milestone": data.get("milestone", default_m),
                "prerequisite_task_ids": data.get("prerequisite_task_ids", []),
                "is_test_gate": data.get("is_test_gate", False),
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

    def get_dynamic_timeline_data(self) -> dict:
        configs = self.get_milestone_configs()
        all_tasks = self.get_filtered_tasks()
        total_project_tasks = len(all_tasks)

        timeline_milestones = []
        total_weighted_progress = 0.0

        for config in configs:
            m_name = config["name"]
            m_key = config.get("key", m_name[:7])
            m_color = config.get("color", "#2196F3")
            m_dates = config.get("dates", "")
            m_deliverables = config.get("deliverables", [])
            m_test_title = config.get("test_gate_title", f"{m_key} Test Suite")
            m_test_lead = config.get("test_lead", "Ntiyiso & Loveness")

            m_tasks = [t for t in all_tasks if t.get("milestone") == m_name or t.get("milestone", "").startswith(m_key)]
            total_m_tasks = len(m_tasks)
            completed_m_tasks = sum(1 for t in m_tasks if t.get("status") == "Completed")

            if total_project_tasks > 0:
                dynamic_weight = round((total_m_tasks / total_project_tasks) * 100.0, 1)
            else:
                dynamic_weight = round(100.0 / len(configs), 1)

            if total_m_tasks > 0:
                progress_pct = round((completed_m_tasks / total_m_tasks) * 100.0, 1)
            else:
                progress_pct = 0.0

            weighted_contrib = (dynamic_weight * progress_pct) / 100.0
            total_weighted_progress += weighted_contrib

            test_task = next((t for t in m_tasks if t.get("is_test_gate") or "TEST:" in t.get("title", "")), None)
            test_status = test_task.get("status") if test_task else "Planned"

            timeline_milestones.append({
                "key": m_key,
                "name": m_name,
                "dates": m_dates,
                "weight": dynamic_weight,
                "progress": progress_pct,
                "color": m_color,
                "total_tasks": total_m_tasks,
                "completed_tasks": completed_m_tasks,
                "deliverables": m_deliverables,
                "test_gate_title": m_test_title,
                "test_lead": m_test_lead,
                "test_status": test_status
            })

        return {
            "total_progress": round(total_weighted_progress, 1),
            "total_project_tasks": total_project_tasks,
            "milestones": timeline_milestones
        }

    def is_task_outdated(self, task: dict) -> bool:
        if task.get("status") == "Completed":
            return False
        due_str = task.get("due_date")
        if not due_str:
            return False
        try:
            d_val = datetime.strptime(due_str, "%Y-%m-%d").date()
            return d_val < date.today()
        except Exception:
            return False

    def create_task(
        self,
        title: str,
        category: str,
        assignees: list[str],
        priority: str,
        due_date: date,
        milestone: str,
        prerequisite_task_ids: list[str] = None,
        is_test_gate: bool = False,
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
            "is_test_gate": is_test_gate,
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
        milestone_filter=None,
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
            task["is_outdated"] = self.is_task_outdated(task)

        def sort_key(t):
            status_order = STATUS_SORT_ORDER.get(t.get("status", "Planned"), 1)
            outdated_order = 0 if t.get("is_outdated") else 1
            blocker_order = 0 if t.get("is_blocker") else 1
            due_date_str = t.get("due_date", "9999-99-99")
            return (status_order, outdated_order, blocker_order, due_date_str)

        raw_tasks.sort(key=sort_key)
        return raw_tasks

    def get_task_by_id(self, task_id: str) -> dict | None:
        try:
            task = self.collection.find_one({"_id": self._parse_id(task_id)})
            if task:
                task["_id"] = str(task["_id"])
                task["is_outdated"] = self.is_task_outdated(task)
            return task
        except Exception:
            return None

    def check_task_dependencies(self, task_id: str) -> tuple[bool, list[str]]:
        task = self.get_task_by_id(task_id)
        if not task:
            return True, []

        unmet_reasons = []

        prereq_ids = task.get("prerequisite_task_ids", [])
        for pid in prereq_ids:
            ptask = self.get_task_by_id(pid)
            if ptask and ptask.get("status") != "Completed":
                unmet_reasons.append(f"Prerequisite Task '{ptask['title']}' (`{ptask.get('milestone', 'Prior Slice')}`) is {ptask.get('status')}.")

        configs = self.get_milestone_configs()
        milestone_order = {c["name"]: i for i, c in enumerate(configs)}
        current_milestone = task.get("milestone", configs[0]["name"] if configs else "")
        current_idx = milestone_order.get(current_milestone, 0)

        if current_idx > 0:
            prior_milestone = configs[current_idx - 1]["name"]
            prior_tasks = self.get_filtered_tasks(milestone_filter=prior_milestone)
            
            prior_test_tasks = [t for t in prior_tasks if t.get("is_test_gate") or "TEST:" in t.get("title", "")]
            incomplete_tests = [t for t in prior_test_tasks if t.get("status") != "Completed"]
            if incomplete_tests:
                unmet_reasons.append(f"Test Gate Lock: Deliverable Unit Test '{incomplete_tests[0]['title']}' in `{prior_milestone[:14]}...` must be Completed first.")
            
            prior_must_haves = [t for t in prior_tasks if t.get("scope_type") == "Must-Have (Demo MVP)"]
            incomplete_priors = [t for t in prior_must_haves if t.get("status") != "Completed"]
            if incomplete_priors:
                unmet_reasons.append(f"Milestone Lock: {len(incomplete_priors)} Must-Have task(s) in `{prior_milestone[:14]}...` remain incomplete.")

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

        configs = self.get_milestone_configs()
        default_m = configs[0]["name"] if configs else ""

        self.collection.update_one(
            {"_id": self._parse_id(task_id)},
            {"$set": {
                "title": data.get("title"),
                "category": data.get("category"),
                "milestone": data.get("milestone", default_m),
                "prerequisite_task_ids": data.get("prerequisite_task_ids", []),
                "is_test_gate": data.get("is_test_gate", False),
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