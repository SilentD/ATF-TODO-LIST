from requests import session
import streamlit as st
from datetime import date, datetime
from repositories.todo_repository import TodoRepository

st.set_page_config(page_title="ATF Cohort 1 - Team Task Board", page_icon="📋", layout="wide")

repo = TodoRepository()

st.title("📋The Problem Chasers — Live Coordination & Pace Hub")
st.caption("")

TEAM_ROLES = [
    "Final Year CS",
    "Advanced Diploma CS",
    "Junior CS",
    "Honors EE",
    "Management Eng"
]
CATEGORIES = ["AI Agents", "Database", "UI/UX", "Security", "Admin/Pitch", "QA & Testing"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
STATUS_OPTIONS = ["Planned", "In Progress", "Completed"]
SCOPE_TYPES = ["Must-Have (Demo MVP)", "Nice-to-Have (Post-Demo)"]

# Initialize active modal state
if "edit_task_id" not in st.session_state:
    st.session_state.edit_task_id = None

# --- SECTION 1: BLOCKER ALERT BANNER ---
all_active_tasks = repo.get_filtered_tasks()
active_blockers = [t for t in all_active_tasks if t.get("is_blocker") and t.get("status") != "Completed"]

if active_blockers:
    st.error(f"🚨 **CRITICAL BLOCKER ALERT**: {len(active_blockers)} active task(s) are blocking team progress!")
    for b in active_blockers:
        assignees_str = ", ".join(b.get("assignees", []))
        st.warning(f"• **{b['title']}** (`{b['category']}`) — Assignees: {assignees_str}\n  *Blocker Notes:* {b.get('blocking_notes', 'N/A')}")
    st.markdown("---")

# --- SECTION 2: TASK CREATION FORM ---
with st.expander("➕ Add New Team Task", expanded=False):
    with st.form("create_task_form", clear_on_submit=True):
        col_title, col_cat, col_scope = st.columns([3, 1.5, 1.5])
        with col_title:
            title = st.text_input("Task Title *", placeholder="e.g., Implement Pydantic schema validation in ValidatorAgent")
        with col_cat:
            category = st.selectbox("Category", CATEGORIES)
        with col_scope:
            scope_type = st.selectbox("Scope Guardrail", SCOPE_TYPES)

        col_assign, col_prio, col_due = st.columns([2.5, 1, 1])
        with col_assign:
            assignees = st.multiselect("Assignees *", TEAM_ROLES, default=["Final Year CS"])
        with col_prio:
            priority = st.selectbox("Priority", PRIORITIES, index=1)
        with col_due:
            due_date = st.date_input("Due Date", value=date.today())

        col_b_check, col_b_notes = st.columns([1, 3])
        with col_b_check:
            is_blocker = st.checkbox("🚩 Mark as Active Blocker")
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
                repo.create_task(
                    title=title.strip(),
                    category=category,
                    assignees=assignees,
                    priority=priority,
                    due_date=due_date,
                    scope_type=scope_type,
                    is_blocker=is_blocker,
                    blocking_notes=blocking_notes.strip(),
                    context_notes=context_notes.strip(),
                    demo_checklist_item=demo_item.strip()
                )
                st.success(f"Task '{title}' created successfully!")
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
    filter_priority = st.selectbox("Priority", ["All"] + PRIORITIES)
with f_col4:
    filter_status = st.selectbox("Status", ["All"] + STATUS_OPTIONS)
with f_col5:
    filter_scope = st.selectbox("Scope Guardrail", ["All"] + SCOPE_TYPES)

# Fetch filtered tasks
tasks = repo.get_filtered_tasks(
    assignee_filter=filter_assignees,
    category_filter=filter_category,
    priority_filter=filter_priority,
    status_filter=filter_status,
    scope_filter=filter_scope
)

st.divider()

# --- SECTION 4: MODAL DIALOG FOR TASK DETAIL & UPDATE ---
def render_task_modal(task_id: str):
    task = repo.get_task_by_id(task_id)
    if not task:
        st.error("Task not found.")
        st.session_state.edit_task_id = None
        return

    st.markdown(f"### 🔍 Task View & Edit: {task['title']}")
    
    with st.form(f"edit_task_form_{task_id}"):
        col1, col2 = st.columns([3, 1.5])
        with col1:
            u_title = st.text_input("Title", value=task.get("title", ""))
        with col2:
            u_status = st.selectbox("Status Lifecycle", STATUS_OPTIONS, index=STATUS_OPTIONS.index(task.get("status", "Planned")))

        c1, c2, c3 = st.columns(3)
        with c1:
            u_category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(task.get("category", CATEGORIES[0])))
        with c2:
            u_priority = st.selectbox("Priority", PRIORITIES, index=PRIORITIES.index(task.get("priority", "Medium")))
        with c3:
            u_scope = st.selectbox("Scope Guardrail", SCOPE_TYPES, index=SCOPE_TYPES.index(task.get("scope_type", SCOPE_TYPES[0])))

        u_assignees = st.multiselect("Assignees", TEAM_ROLES, default=task.get("assignees", []))

        try:
            d_val = datetime.strptime(str(task.get("due_date")), "%Y-%m-%d").date() if isinstance(task.get("due_date"), str) else date.today()
        except Exception:
            d_val = date.today()
            
        u_due_date = st.date_input("Due Date", value=d_val)

        st.markdown("---")
        u_is_blocker = st.checkbox("🚨 Mark as Active Blocker", value=task.get("is_blocker", False))
        u_blocking_notes = st.text_input("Blocker Notes", value=task.get("blocking_notes", ""))
        u_context_notes = st.text_area("Context & Handoff Notes (Endpoints, Tracebacks, Guidelines)", value=task.get("context_notes", ""), height=100)
        u_demo_item = st.text_input("Pitch & Demo Readiness Item", value=task.get("demo_checklist_item", ""))

        b_save, b_cancel = st.columns([1, 1])
        with b_save:
            submitted = st.form_submit_button("💾 Save Changes")
        with b_cancel:
            close_clicked = st.form_submit_button("❌ Close ")

        if submitted:
            update_data = {
                "title": u_title.strip(),
                "category": u_category,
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
            repo.update_task_full(task_id, update_data)
            st.session_state.edit_task_id = None
            st.success("Task updated successfully!")
            st.rerun()

        if close_clicked:
            st.session_state.edit_task_id = None
            st.rerun()

# If modal is active, display it in a clean container block
if st.session_state.edit_task_id:
    st.info("💡 **Task Detail & Edit Modal Active** — Review and update full details below.")
    with st.container(border=True):
        render_task_modal(st.session_state.edit_task_id)
    st.divider()

# --- SECTION 5: CRITICAL INFO TABLE DISPLAY ---
st.subheader(f"📌 Task Overview ({len(tasks)} Tasks)")

if not tasks:
    st.info("No tasks match the selected filter criteria.")
else:
    # High-level Metrics Summary
    planned_cnt = sum(1 for t in tasks if t["status"] == "Planned")
    in_prog_cnt = sum(1 for t in tasks if t["status"] == "In Progress")
    completed_cnt = sum(1 for t in tasks if t["status"] == "Completed")
    must_have_cnt = sum(1 for t in tasks if t.get("scope_type") == "Must-Have (Demo MVP)")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📋 Planned", planned_cnt)
    m2.metric("⚙️ In Progress", in_prog_cnt)
    m3.metric("✅ Completed", completed_cnt)
    m4.metric("🎯 Must-Have MVP", must_have_cnt)

    st.markdown("---")

    # Critical Info Table Header
    h1, h2, h3, h4, h5, h6 = st.columns([1, 3, 1.8, 2, 1.2, 1.2])
    h1.markdown("**Status**")
    h2.markdown("**Title**")
    h3.markdown("**Category**")
    h4.markdown("**Assignees**")
    h5.markdown("**Priority**")
    h6.markdown("**View / Edit**")

    for task in tasks:
        r1, r2, r3, r4, r5, r6 = st.columns([1, 3, 1.8, 2, 1.2, 1.2])
        due=task.get("due_date")
        today= date.today()
        
        # 1. Status Badge
        with r1:
            status=task.get("status")
            expiry = "Expired" if  (str(status) != "Completed") and (today < date.fromisoformat(str(due))) else ""
            st.caption(f"`{task.get('status', 'Planned')} ` {expiry.upper()}")

        # 2. Title + Blocker Indicator
        with r2:
            title_prefix = "🚨 " if task.get("is_blocker") else ("⚙️ " if task.get("status") == "In Progress" else "📝 ")
            if task.get("status") == "Completed":
                st.markdown(f"~~{task['title']}~~")
            else:
                st.markdown(f"{title_prefix}**{task['title']}**")

        # 3. Category & Scope Badge
        with r3:
            scope_badge = " [Must-Have]" if task.get("scope_type") == "Must-Have (Demo MVP)" else ""
            st.caption(f"`{task['category']}`{scope_badge}")

        # 4. Assignees
        with r4:
            assignee_str = ", ".join(task.get("assignees", []))
            st.text(assignee_str)

        # 5. Priority Badge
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

        # 6. View & Edit Action Button (opens View Modal)
        with r6:
            if st.button("🔍 View/Edit", key=f"btn_edit_{task['_id']}"):
                st.session_state.edit_task_id = task["_id"]
                st.rerun()