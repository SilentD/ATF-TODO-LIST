import math
import streamlit as st
from datetime import date, datetime
from repositories.todo_repository import TodoRepositoryV8

st.set_page_config(page_title="ATF Pace Hub ", page_icon="📋", layout="wide")

repo = TodoRepositoryV8()

# Fetch dynamic milestone configurations directly from MongoDB database data
db_milestone_configs = repo.get_milestone_configs()
MILESTONES = [m["name"] for m in db_milestone_configs]

st.title("The Problem Crushers— Live Coordination & Pace Hub (v8.0)")
st.caption("You dont have to be great to start, but you have to start to be great")

TEAM_MEMBERS = [
    "Ledwaba (Team Lead / Mgmt Eng)",
    "Dumisani (Co-Lead / Core Dev Lead)",
    "Shivendra (EE Postgraduate)",
    "Ntiyiso (CS Postgrad / Testing Lead)",
    "Loveness (Junior CS / Testing Co-Lead)"
]

CATEGORIES = ["AI Agents", "Database", "UI/UX", "Security", "Admin/Pitch", "QA & Testing"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
STATUS_OPTIONS = ["Planned", "In Progress", "Completed"]
SCOPE_TYPES = ["Must-Have (Demo MVP)", "Nice-to-Have (Post-Demo)"]

if "edit_task_id" not in st.session_state:
    st.session_state.edit_task_id = None

# --- SECTION 1: DYNAMIC TIMELINE & EXPANDABLE MILESTONE LEGEND ---
timeline_data = repo.get_dynamic_timeline_data()
total_progress = timeline_data["total_progress"]
total_project_tasks = timeline_data["total_project_tasks"]
milestones_list = timeline_data["milestones"]

st.subheader(f"📊 Project Pace & Milestone Timeline ({total_progress:.0f}% Overall Progress | {total_project_tasks} Total Tasks)")

# Render Stacked Bar Widget
bar_segments = []
for m in milestones_list:
    m_name = m["name"]
    m_weight = m["weight"]
    m_progress = m["progress"]
    m_color = m["color"]
    m_dates = m["dates"]
    
    bar_segments.append(
        f'<div style="width: {m_weight}%; height: 100%; background-color: #333333; '
        f'border-right: 2px solid #1e1e1e; box-sizing: border-box; position: relative;" '
        f'title="{m_name}: {m_progress:.1f}% complete (Dynamic Wt: {m_weight}%) | {m_dates}">'
        f'<div style="width: {m_progress}%; height: 100%; background-color: {m_color}; transition: width 0.3s;"></div>'
        f'</div>'
    )

html_bar_code = (
    f'<div style="width: 100%; height: 26px; display: flex; border-radius: 13px; '
    f'overflow: hidden; margin: 10px 0; background-color: #1e1e1e; box-shadow: inset 0 2px 4px rgba(0,0,0,0.5);">'
    f'{"".join(bar_segments)}'
    f'</div>'
)

if hasattr(st, "html"):
    st.html(html_bar_code)
else:
    st.markdown(html_bar_code, unsafe_allow_html=True)

# INTERACTIVE EXPANDABLE LEGEND
st.markdown(" 🗺️ Click to Expand Details & Deliverable Tests)")
leg_cols = st.columns(len(milestones_list))

for i, m in enumerate(milestones_list):
    with leg_cols[i]:
        with st.expander(f"📌 **{m['key']}** — {m['progress']:.0f}% Complete", expanded=False):
            st.markdown(f"**{m['name']}**")
            st.markdown(f"📅 **Schedule:** `{m['dates']}`")
            st.markdown(f"⚖️ **Dynamic Weight:** `{m['weight']:.1f}%` *(based on {m['total_tasks']}/{total_project_tasks} tasks)*")
            st.markdown(f"📈 **Status:** `{m['completed_tasks']}/{m['total_tasks']} Tasks Completed`")
            st.markdown("---")
            st.markdown("📦 **Key Deliverables:**")
            for d in m.get("deliverables", []):
                st.markdown(f"• {d}")
            st.markdown("---")
            st.markdown(f"🧪 **Deliverable Test Gate:**")
            st.markdown(f"• `{m.get('test_gate_title')}`")
            st.markdown(f"• **Test Leads:** {m.get('test_lead')}")
            test_status_icon = "✅" if m.get("test_status") == "Completed" else "⏳"
            st.caption(f"Gate Status: {test_status_icon} `{m.get('test_status', 'Planned')}`")

# Dynamic Milestone Creation Modal / Expander
with st.expander("➕ Add Custom Milestone Slice with Deliverables List", expanded=False):
    with st.form("add_milestone_form_v8"):
        col_m1, col_m2, col_m3 = st.columns([1.5, 2.5, 1.5])
        with col_m1:
            m_key_in = st.text_input("Slice Key *", value=f"Slice {len(milestones_list)}")
        with col_m2:
            m_name_in = st.text_input("Full Slice Name *", placeholder="e.g., Slice 5: Security Audit & Production Hardening")
        with col_m3:
            m_dates_in = st.text_input("Schedule Dates", value="Mar 20 - Apr 15, 2027")

        m_deliv_raw = st.text_area("Deliverables List (One per line)", placeholder="Deliverable 1\nDeliverable 2\nDeliverable 3")
        m_test_title_in = st.text_input("Mandatory Unit Test Gate Title", value=f"M{len(milestones_list)}-TEST: Production Gate Suite")
        m_color_in = st.color_picker("Timeline Bar Color", value="#9C27B0")

        submit_m = st.form_submit_button("💾 Save New Milestone")
        if submit_m:
            if not m_name_in.strip():
                st.error("Please enter a milestone name.")
            else:
                deliv_list = [d.strip() for d in m_deliv_raw.split("\n") if d.strip()]
                repo.add_milestone_config(
                    key=m_key_in.strip(),
                    name=m_name_in.strip(),
                    dates=m_dates_in.strip(),
                    deliverables=deliv_list,
                    test_gate_title=m_test_title_in.strip(),
                    color=m_color_in
                )
                st.success(f"Milestone '{m_name_in}' created! Dynamic weights recalculated.")
                st.rerun()


st.divider()

# --- SECTION 2: ALERTS ---
all_active_tasks = repo.get_filtered_tasks()
active_blockers = [t for t in all_active_tasks if t.get("is_blocker") and t.get("status") != "Completed"]
outdated_tasks = [t for t in all_active_tasks if t.get("is_outdated") and t.get("status") != "Completed"]

if active_blockers or outdated_tasks:
    alert_cols = st.columns(2 if (active_blockers and outdated_tasks) else 1)
    idx = 0
    if active_blockers:
        with alert_cols[idx]:
            st.error(f"🚨 **CRITICAL BLOCKER ALERT**: {len(active_blockers)} active task(s) blocking team progress!")
            for b in active_blockers:
                st.caption(f"• **{b['title']}** (`{b['category']}`) — Assignees: {', '.join(b.get('assignees', []))}")
        idx += 1
    if outdated_tasks:
        with alert_cols[idx]:
            st.warning(f"⏰ **OUTDATED TASK ALERT**: {len(outdated_tasks)} active task(s) past due date!")
            for o in outdated_tasks:
                st.caption(f"• **{o['title']}** (Due: `{o.get('due_date')}`) — Assignees: {', '.join(o.get('assignees', []))}")
    st.markdown("---")

# --- SECTION 3: TASK CREATION FORM WITH DB-DRIVEN MILESTONE SELECTOR ---
with st.expander("➕ Add New Task / Deliverable Unit Test Gate Task", expanded=False):
    with st.form("create_task_form_v8", clear_on_submit=True):
        col_title, col_cat, col_mile = st.columns([2.5, 1.2, 1.8])
        with col_title:
            title = st.text_input("Task Title *", placeholder="e.g., M1-TEST: Pytest Ingestion & Graph Validation Gate")
        with col_cat:
            category = st.selectbox("Category", CATEGORIES, index=5 if "TEST:" in title else 0)
        with col_mile:
            # Populated from database data
            milestone = st.selectbox("Milestone ", MILESTONES)

        col_assign, col_prio, col_due, col_scope = st.columns([2, 1, 1, 1.2])
        with col_assign:
            assignees = st.multiselect("Assignees *", TEAM_MEMBERS, default=["Ntiyiso (CS Postgrad / Testing Lead)", "Loveness (Junior CS / Testing Co-Lead)"])
        with col_prio:
            priority = st.selectbox("Priority", PRIORITIES, index=2)
        with col_due:
            due_date = st.date_input("Due Date", value=date.today())
        with col_scope:
            scope_type = st.selectbox("Scope Guardrail", SCOPE_TYPES)

        # Mandatory Test Gate Checkbox
        is_test_gate = st.checkbox("🧪 Mark as Mandatory Unit Test Gate Task", value="TEST:" in title)

        existing_task_map = {f"{t['title']} ({t.get('milestone', '')[:7]})": t['_id'] for t in all_active_tasks}
        selected_prereqs = st.multiselect("Explicit Task Prerequisites (Optional)", list(existing_task_map.keys()))

        col_b_check, col_b_notes = st.columns([1, 3])
        with col_b_check:
            is_blocker = st.checkbox("🚩 Mark as Active Blocker")
        with col_b_notes:
            blocking_notes = st.text_input("Blocker Details", placeholder="What or who is waiting on this task?")

        context_notes = st.text_area("Context & Test Handoff Notes", height=70)
        demo_item = st.text_input("Pitch & Demo Readiness Checklist Item", placeholder="e.g., Verified micro-F1 >= 0.50 precision target in CI")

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
                    is_test_gate=is_test_gate,
                    scope_type=scope_type,
                    is_blocker=is_blocker,
                    blocking_notes=blocking_notes.strip(),
                    context_notes=context_notes.strip(),
                    demo_checklist_item=demo_item.strip()
                )
                st.success(f"Task '{title}' created under `{milestone}`!")
                st.rerun()

st.divider()

# --- SECTION 4: TASK FILTERS WITH DB-DRIVEN MILESTONE CHOICES ---
st.subheader("🔍 Task Filters")
f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns(5)

with f_col1:
    filter_assignees = st.multiselect("Assignee(s)", TEAM_MEMBERS)
with f_col2:
    filter_category = st.selectbox("Category", ["All"] + CATEGORIES)
with f_col3:
    # Populated dynamically from DB milestone data
    filter_milestone = st.selectbox("Milestone Slice", ["All"] + MILESTONES)
with f_col4:
    filter_status = st.selectbox("Status", ["All"] + STATUS_OPTIONS)
with f_col5:
    filter_scope = st.selectbox("Scope Guardrail", ["All"] + SCOPE_TYPES)

tasks = repo.get_filtered_tasks(
    assignee_filter=filter_assignees,
    category_filter=filter_category,
    milestone_filter=filter_milestone,
    status_filter=filter_status,
    scope_filter=filter_scope
)

st.divider()

# --- SECTION 5: MODAL DIALOG WITH DB-DRIVEN MILESTONE SELECTOR ---
def render_task_modal(task_id: str):
    task = repo.get_task_by_id(task_id)
    if not task:
        st.error("Task not found.")
        st.session_state.edit_task_id = None
        return

    st.markdown(f"### 🔍 Task View & Edit: {task['title']}")
    
    if task.get("is_test_gate"):
        st.info("🧪 **MANDATORY UNIT TEST GATE TASK**: Led by Ntiyiso & Loveness. Dependent milestone tasks require this test to be Completed!")

    if task.get("is_outdated"):
        st.error(f"⏰ **TASK OVERDUE**: Due date was `{task.get('due_date')}`. Update schedule or mark Completed.")

    satisfied, reasons = repo.check_task_dependencies(task_id)
    if not satisfied:
        st.warning(f"🔒 **DEPENDENCY LOCK ACTIVE**: {reasons[0]}")
    else:
        st.success("🔓 **ALL DEPENDENCIES SATISFIED**: Task is unlocked and ready for execution.")

    # Fetch DB milestones dynamically for the edit form
    current_db_milestones = [m["name"] for m in repo.get_milestone_configs()]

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
            # DB-driven milestone selection in edit modal
            task_m = task.get("milestone", "")
            m_idx = current_db_milestones.index(task_m) if task_m in current_db_milestones else 0
            u_milestone = st.selectbox("Milestone Slice (DB Data)", current_db_milestones, index=m_idx)
        with c3:
            u_priority = st.selectbox("Priority", PRIORITIES, index=PRIORITIES.index(task.get("priority", "Medium")))

        u_assignees = st.multiselect("Assignees", TEAM_MEMBERS, default=task.get("assignees", []))
        u_scope = st.selectbox("Scope Guardrail", SCOPE_TYPES, index=SCOPE_TYPES.index(task.get("scope_type", SCOPE_TYPES[0])))

        try:
            d_val = datetime.strptime(task.get("due_date"), "%Y-%m-%d").date() if isinstance(task.get("due_date"), str) else date.today()
        except Exception:
            d_val = date.today()
            
        u_due_date = st.date_input("Due Date", value=d_val)

        st.markdown("---")
        u_is_test_gate = st.checkbox("🧪 Mark as Mandatory Unit Test Gate Task", value=task.get("is_test_gate", False))
        u_is_blocker = st.checkbox("🚨 Mark as Active Blocker", value=task.get("is_blocker", False))
        u_blocking_notes = st.text_input("Blocker Notes", value=task.get("blocking_notes", ""))
        u_context_notes = st.text_area("Context & Test Handoff Notes", value=task.get("context_notes", ""), height=100)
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
                "is_test_gate": u_is_test_gate,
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
                st.success("Task updated successfully!")
                st.rerun()

        if close_clicked:
            st.session_state.edit_task_id = None
            st.rerun()

if st.session_state.edit_task_id:
    st.info("💡 **Task Detail & Edit Modal Active** — Review and update details below.")
    with st.container(border=True):
        render_task_modal(st.session_state.edit_task_id)
    st.divider()

# --- SECTION 6: TASK TABLE DISPLAY ---
st.subheader(f"📌 Task Overview ({len(tasks)} Tasks)")


if not tasks:
    st.info("No tasks match the selected filter criteria.")
else:
    # 1. Calculate metrics across ALL filtered tasks (before slicing)
    in_prog_cnt = sum(1 for t in tasks if t["status"] == "In Progress")
    planned_cnt = sum(1 for t in tasks if t["status"] == "Planned")
    outdated_cnt = sum(
        1 for t in tasks if t.get("is_outdated") and t["status"] != "Completed"
    )
    completed_cnt = sum(1 for t in tasks if t["status"] == "Completed")
    must_have_cnt = sum(
        1 for t in tasks if t.get("scope_type") == "Must-Have (Demo MVP)"
    )

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("⚙️ In Progress", in_prog_cnt)
    m2.metric("📋 Planned", planned_cnt)
    m3.metric("⏰ Outdated", outdated_cnt)
    m4.metric("✅ Completed", completed_cnt)
    m5.metric("🎯 Must-Have MVP", must_have_cnt)

    st.markdown("---")

    # 2. Pagination Logic (4 items per page)
    ITEMS_PER_PAGE = 4
    total_pages = max(1, math.ceil(len(tasks) / ITEMS_PER_PAGE))

    if "task_page" not in st.session_state:
        st.session_state.task_page = 1

    # Reset to valid page if filtering reduces the total number of pages
    if st.session_state.task_page > total_pages:
        st.session_state.task_page = total_pages

    start_idx = (st.session_state.task_page - 1) * ITEMS_PER_PAGE
    end_idx = start_idx + ITEMS_PER_PAGE
    paginated_tasks = tasks[start_idx:end_idx]

    # 3. Table Headers
    h1, h2, h3, h4, h5, h6 = st.columns([1, 2.5, 2, 1.8, 1, 1])
    h1.markdown("**Status Lifecycle**")
    h2.markdown("**Title & Badges**")
    h3.markdown("**Milestone Slice**")
    h4.markdown("**Assignees**")
    h5.markdown("**Priority**")
    h6.markdown("**View / Edit**")

    # 4. Loop ONLY over the 4 paginated tasks
    for task in paginated_tasks:
        r1, r2, r3, r4, r5, r6 = st.columns([1, 2.5, 2, 1.8, 1, 1])
        satisfied, _ = repo.check_task_dependencies(task["_id"])
        dep_icon = "🔓" if satisfied else "🔒"
        outdated_tag = " ⏰ [OVERDUE]" if task.get("is_outdated") else ""
        test_gate_tag = " 🧪 [TEST GATE]" if task.get("is_test_gate") else ""

        with r1:
            st.caption(f"{task.get('status', 'Planned')}")
        with r2:
            title_prefix = (
                "🚨 "
                if task.get("is_blocker")
                else ("⚙️ " if task.get("status") == "In Progress" else "📝 ")
            )
            if task.get("status") == "Completed":
                st.markdown(f"~~{dep_icon} {task['title']}~~{test_gate_tag}")
            else:
                st.markdown(
                    f"{title_prefix}{dep_icon} **{task['title']}**{test_gate_tag}{outdated_tag}"
                )
        with r3:
            st.caption(f"{task.get('milestone', MILESTONES[0])[:14]}...")
        with r4:
            clean_assignees = [
                a.split(" (")[0] for a in task.get("assignees", [])
            ]
            st.text(", ".join(clean_assignees))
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
        with r6:
            if st.button("🔍 View/Edit", key=f"btn_edit_{task['_id']}"):
                st.session_state.edit_task_id = task["_id"]
                st.rerun()

    # 5. Pagination Controls (only show if there is more than 1 page)
    if total_pages > 1:
        st.markdown("---")
        p1, p2, p3 = st.columns([1, 2, 1])
        with p1:
            if st.button(
                "⬅️ Previous",
                disabled=(st.session_state.task_page <= 1),
                use_container_width=True,
            ):
                st.session_state.task_page -= 1
                st.rerun()
        with p2:
            st.markdown(
                f"<div style='text-align: center; padding-top: 5px;'>Page <b>{st.session_state.task_page}</b> of <b>{total_pages}</b> ({len(tasks)} tasks)</div>",
                unsafe_allow_html=True,
            )
        with p3:
            if st.button(
                "Next ➡️",
                disabled=(st.session_state.task_page >= total_pages),
                use_container_width=True,
            ):
                st.session_state.task_page += 1
                st.rerun()
