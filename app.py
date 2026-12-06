from sqlalchemy import True_
import streamlit as st
from datetime import date, datetime
from repositories.todo_repository import TodoRepositoryV4, MILESTONES

st.set_page_config(page_title="The Problem Crushers - Automated Task Hub", page_icon="📋", layout="wide")

repo = TodoRepositoryV4()

st.title("The Problem Crushers — Live Todo App")
st.caption("Simple is exquisite, grassroots to greatness.")

TEAM_ROLES = [
    "Final Year CS",
    "Advanced Diploma CS",
    "Junior CS",
    "Honors EE",
    "Management Eng"
]
CATEGORIES = ["AI Agents", "Database", "UI/UX", "Security", "Admin/Pitch", "QA & Testing"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
STATUS_OPTIONS = ["In Progress", "Planned", "Completed"]
SCOPE_TYPES = ["Must-Have (Demo MVP)", "Nice-to-Have (Post-Demo)"]

# Active modal state
if "edit_task_id" not in st.session_state:
    st.session_state.edit_task_id = None

today_date = date.today()

# --- SECTION 1: BLOCKER & OUTDATED TASK ALERT BANNERS ---
all_active_tasks = repo.get_filtered_tasks(target_date=today_date)
active_blockers = [t for t in all_active_tasks if t.get("is_blocker") and t.get("status") != "Completed"]
outdated_tasks = [t for t in all_active_tasks if repo.is_task_outdated(t, today_date)]

col_b_alert, col_o_alert = st.columns(2)

with col_b_alert:
    if active_blockers:
        st.error(f"🚨 **CRITICAL BLOCKER ALERT**: {len(active_blockers)} active task(s) blocking team progress!")
        for b in active_blockers:
            assignees_str = ", ".join(b.get("assignees", []))
            st.warning(f"• **{b['title']}** (`{b['category']}`) — Assignees: {assignees_str}\n  *Blocker Notes:* {b.get('blocking_notes', 'N/A')}")
    else:
        st.success("✅ **NO ACTIVE BLOCKERS**: Team workflow is clear.")

with col_o_alert:
    if outdated_tasks:
        st.error(f"⏰ **OUTDATED TASK ALERT**: {len(outdated_tasks)} active task(s) past due date!")
        for ot in outdated_tasks:
            st.warning(f"• **{ot['title']}** — Due: `{ot.get('due_date')}` | Status: `{ot.get('status')}` | Assignees: {', '.join(ot.get('assignees', []))}")
    else:
        st.success("🎉 **NO OUTDATED TASKS**: All active deliverables on schedule.")

st.divider()

# --- SECTION 2: TASK CREATION FORM ---
with st.expander("➕ Add New Team Task ", expanded=False):
    with st.form("create_task_form_v4", clear_on_submit=True):
        col_title, col_cat, col_mile = st.columns([2.5, 1.2, 1.8])
        with col_title:
            title = st.text_input("Task Title *", placeholder="e.g., Implement Pytest unit suite for WorkflowAgent")
        with col_cat:
            category = st.selectbox("Category", CATEGORIES,accept_new_options=True)
        with col_mile:
            milestone = st.selectbox("Milestone / Target Slice", MILESTONES,accept_new_options=True)

        col_assign, col_prio, col_due, col_scope = st.columns([2, 1, 1, 1.2])
        with col_assign:
            assignees = st.multiselect("Assignees *", TEAM_ROLES, default=["Final Year CS"])
        with col_prio:
            priority = st.selectbox("Priority", PRIORITIES, index=1)
        with col_due:
            due_date = st.date_input("Due Date", value=today_date)
        with col_scope:
            scope_type = st.selectbox("Scope Guardrail", SCOPE_TYPES)

        # Optional Prerequisite Selection
        existing_task_map = {f"{t['title']} ({t.get('milestone', '')[:7]})": t['_id'] for t in all_active_tasks}
        selected_prereqs = st.multiselect("Explicit Task Prerequisites (Optional)", list(existing_task_map.keys()))

        col_b_check, col_b_notes = st.columns([1, 3])
        with col_b_check:
            is_blocker = st.checkbox("🚩 Mark as Active Blocker",key="is_bloker")
        with col_b_notes:
            blocking_notes = st.text_input("Blocker Details", placeholder="What or who is waiting on this task?")

        context_notes = st.text_area("Context & Handoff Notes (API endpoints, code snippets, docs)", height=70)
        demo_item = st.text_input("Pitch & Demo Readiness Checklist Item", placeholder="e.g., Validates live schema auto-healing in pitch")

        submitted = st.form_submit_button("Submit Task")
        if submitted:
            if not title.strip():
                st.error("Please enter a task title.")
            elif not assignees:
                st.error("Please select at least one assignee.")
            else:
                prereq_ids = [existing_task_map[k] for k in selected_prereqs]
                repo.create_task(
                    title=title.strip(),
                    category=category,
                    assignees=assignees,
                    priority=priority,
                    due_date=due_date,
                    milestone=milestone,
                    prerequisite_task_ids=prereq_ids,
                    scope_type=scope_type,
                    is_blocker=is_blocker,
                    blocking_notes=blocking_notes.strip(),
                    context_notes=context_notes.strip(),
                    demo_checklist_item=demo_item.strip()
                )
                st.success(f"Task '{title}' created successfully under `{milestone}`!")
                st.rerun()

st.divider()

# --- SECTION 3: INTERACTIVE FILTER BAR ---
st.subheader("🔍 Task Filters")
f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns(5)

with f_col1:
    filter_assignees = st.multiselect("Assignee(s)", TEAM_ROLES)
with f_col2:
    filter_category = st.selectbox("Category", ["All"] + CATEGORIES)
with f_col3:
    filter_milestone = st.selectbox("Milestone Slice", ["All"] + MILESTONES)
with f_col4:
    filter_status = st.selectbox("Status", ["All"] + ["In Progress", "Planned", "Completed"])
with f_col5:
    filter_scope = st.selectbox("Scope Guardrail", ["All"] + SCOPE_TYPES)

# Fetch filtered tasks (Strictly sorted: In Progress -> Planned -> Completed, with Outdated prioritized)
tasks = repo.get_filtered_tasks(
    assignee_filter=filter_assignees,
    category_filter=filter_category,
    milestone_filter=filter_milestone,
    status_filter=filter_status,
    scope_filter=filter_scope,
    target_date=today_date
)

st.divider()

# --- SECTION 4: MODAL DIALOG WITH DEPENDENCY & OUTDATED CHECK ---
def render_task_modal(task_id: str):
    task = repo.get_task_by_id(task_id)
    if not task:
        st.error("Task not found.")
        st.session_state.edit_task_id = None
        return

    st.markdown(f"### 🔍 Task View & Edit: {task['title']}")
    
    # Outdated Alert
    is_outdated = repo.is_task_outdated(task, today_date)
    if is_outdated:
        st.error(f"⏰ **TASK IS OUTDATED / OVERDUE**: Due date was `{task.get('due_date')}`. Please update due date or complete task.")

    # Dependency Lock Check
    satisfied, reasons = repo.check_task_dependencies(task_id)
    if not satisfied:
        st.warning(f"🔒 **DEPENDENCY LOCK ACTIVE**: {reasons[0]}")
    else:
        st.success("🔓 **ALL DEPENDENCIES SATISFIED**: Task is unlocked and ready for execution.")

    with st.form(f"edit_task_form_{task_id}"):
        col1, col2 = st.columns([3, 1.5])
        with col1:
            u_title = st.text_input("Title", value=task.get("title", ""))
        with col2:
            current_status = task.get("status", "Planned")
            u_status_idx = STATUS_OPTIONS.index(current_status) if current_status in STATUS_OPTIONS else 1
            u_status = st.selectbox("Status Lifecycle", STATUS_OPTIONS, index=u_status_idx)

        c1, c2, c3 = st.columns(3)
        with c1:
            u_category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(task.get("category", CATEGORIES[0])),accept_new_options=True)
        with c2:
            u_milestone = st.selectbox("Milestone Slice", MILESTONES, index=MILESTONES.index(task.get("milestone", MILESTONES[0])),accept_new_options=True)
        with c3:
            u_priority = st.selectbox("Priority", PRIORITIES, index=PRIORITIES.index(task.get("priority", "Medium")))

        u_assignees = st.multiselect("Assignees", TEAM_ROLES, default=task.get("assignees", []))
        u_scope = st.selectbox("Scope Guardrail", SCOPE_TYPES, index=SCOPE_TYPES.index(task.get("scope_type", SCOPE_TYPES[0])))

        try:
            d_val = datetime.strptime(str(task.get("due_date")), "%Y-%m-%d").date() if isinstance(task.get("due_date"), str) else today_date
        except Exception:
            d_val = today_date
            
        u_due_date = st.date_input("Due Date", value=d_val)

        st.markdown("---")
        u_is_blocker = st.checkbox("🚨 Mark as Active Blocker", value=task.get("is_blocker", False),key="is_blockers")
        u_blocking_notes = st.text_input("Blocker Notes", value=task.get("blocking_notes", ""))
        u_context_notes = st.text_area("Context & Handoff Notes", value=task.get("context_notes", ""), height=100)
        u_demo_item = st.text_input("Pitch & Demo Readiness Item", value=task.get("demo_checklist_item", ""))

        b_save, b_cancel = st.columns([1, 1])
        with b_save:
            submitted = st.form_submit_button("💾 Save Changes")
        with b_cancel:
            close_clicked = st.form_submit_button("❌ Close Modal")

        if submitted:
            update_data = {
                "title": u_title.strip(),
                "category": u_category,
                "milestone": u_milestone,
                "scope_type": u_scope,
                "assignees": u_assignees,
                "priority": u_priority,
                "status": u_status,
                "due_date": u_due_date.isoformat(),
                "is_blocker": u_is_blocker,
                "blocking_notes": u_blocking_notes.strip(),
                "context_notes": u_context_notes.strip(),
                "demo_checklist_item": u_demo_item.strip()
            }
            success, msg = repo.update_task_full(task_id, update_data)
            if not success:
                st.error(f"❌ {msg}")
            else:
                st.session_state.edit_task_id = None
                st.toast("Task updated successfully!")
                st.rerun()

        if close_clicked:
            st.session_state.edit_task_id = None
            st.rerun()

if st.session_state.edit_task_id:
    st.info("💡 **Task Detail & Edit Modal Active** — Review and update details below.")
    with st.container(border=True):
        render_task_modal(st.session_state.edit_task_id)
    st.divider()

# --- SECTION 5: TASK TABLE WITH LIFECYCLE SORTING & OUTDATED BADGES ---
st.subheader(f"📌 Task Overview ({len(tasks)} Tasks)")

if not tasks:
    st.info("No tasks match the selected filter criteria.")
else:
    in_prog_cnt = sum(1 for t in tasks if t["status"] == "In Progress")
    planned_cnt = sum(1 for t in tasks if t["status"] == "Planned")
    completed_cnt = sum(1 for t in tasks if t["status"] == "Completed")
    outdated_cnt = sum(1 for t in tasks if repo.is_task_outdated(t, today_date))
    must_have_cnt = sum(1 for t in tasks if t.get("scope_type") == "Must-Have (Demo MVP)")
    
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("⚙️ In Progress", in_prog_cnt)
    m2.metric("📋 Planned", planned_cnt)
    m3.metric("⏰ Outdated", outdated_cnt)
    m4.metric("✅ Completed", completed_cnt)
    m5.metric("🎯 Must-Have MVP", must_have_cnt)

    st.markdown("---")

    h1, h2, h3, h4, h5, h6 = st.columns([1.2, 2.5, 1.8, 1.8, 1, 1])
    h1.markdown("**Status Lifecycle**")
    h2.markdown("**Title, Lock & Outdated**")
    h3.markdown("**Milestone Slice**")
    h4.markdown("**Assignees**")
    h5.markdown("**Priority**")
    h6.markdown("**View / Edit**")

    for task in tasks:
        r1, r2, r3, r4, r5, r6 = st.columns([1.2, 2.5, 1.8, 1.8, 1, 1])

        satisfied, _ = repo.check_task_dependencies(task["_id"])
        dep_icon = "🔓" if satisfied else "🔒"
        is_outdated = repo.is_task_outdated(task, today_date)

        # 1. Status Badge Column
        with r1:
            st_val = task.get('status', 'Planned')
            if st_val == "In Progress":
                st.warning("⚙️ In Progress")
            elif st_val == "Planned":
                st.info("📋 Planned")
            else:
                st.success("✅ Completed")

        # 2. Title Column with Outdated & Blocker Indicators
        with r2:
            outdated_badge = " ⏰ **[OVERDUE]**" if is_outdated else ""
            blocker_prefix = "🚨 " if task.get("is_blocker") else ""
            
            if task.get("status") == "Completed":
                st.markdown(f"~~{dep_icon} {task['title']}~~")
            else:
                st.markdown(f"{blocker_prefix}{dep_icon} **{task['title']}**{outdated_badge}")

        # 3. Milestone Slice
        with r3:
            st.caption(f"`{task.get('milestone', MILESTONES[0])[:12]}...`")

        # 4. Assignees
        with r4:
            st.text(", ".join(task.get("assignees", [])))

        # 5. Priority Column
        with r5:
            prio = task.get("priority", "Medium")
            if prio == "Critical":
                st.error("Critical")
            elif prio == "High":
                st.warning("High")
            elif prio == "Medium":
                st.info("Medium")
            else:
                st.caption("Low")

        # 6. View & Edit Action Button
        with r6:
            if st.button("🔍 View/Edit", key=f"btn_edit_{task['_id']}"):
                st.session_state.edit_task_id = task["_id"]
                st.rerun()