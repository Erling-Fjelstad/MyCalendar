from datetime import date, timedelta

import streamlit as st

from database import db
from models.todo import Todo


def todo_list():
    db.init_db()

    st.subheader("To-Do List")

    if "todo_week_monday" not in st.session_state:
        today = date.today()
        st.session_state.todo_week_monday = today - timedelta(days=today.weekday())

    nav_prev, nav_next, nav_label = st.columns(
        [0.06, 0.06, 0.88], vertical_alignment="center", gap="small"
    )

    with nav_prev:
        if st.button("‹", key="todo_week_prev", use_container_width=True):
            st.session_state.todo_week_monday -= timedelta(weeks=1)

    with nav_next:
        if st.button("›", key="todo_week_next", use_container_width=True):
            st.session_state.todo_week_monday += timedelta(weeks=1)

    monday = st.session_state.todo_week_monday
    sunday = monday + timedelta(days=6)
    week_start_iso = monday.isoformat()

    with nav_label:
        st.markdown(f"**{monday.strftime('%b %d')} – {sunday.strftime('%b %d, %Y')}**")

    add_todo_toggle = st.toggle(
        label="Add to-do?",
        value=False,
        key="add_todo_toggle"
    )

    if add_todo_toggle:
        subject = st.text_input(
            label="Subject (optional):",
            placeholder="e.g. Math, Physics ...",
            key="todo_subject_input"
        )

        title = st.text_input(
            label="To-do:",
            placeholder="What needs to be done?",
            key="todo_title_input"
        )

        notes = st.text_input(
            label="Notes (optional):",
            placeholder="Extra details",
            key="todo_notes_input"
        )

        if st.button(label="ADD", type="primary", key="add_todo"):
            if not title.strip():
                st.error("Please enter what needs to be done")
            else:
                todo = Todo(
                    subject=subject.strip(),
                    title=title.strip(),
                    notes=notes.strip(),
                    week_start=week_start_iso
                )
                db.insert_todo(todo)
                st.rerun()

    todos = db.get_todos(week_start=week_start_iso)

    if not todos:
        st.caption("No to-dos for this week yet")
        return

    groups: dict[str, list[dict]] = {}
    for todo_row in todos:
        key = todo_row.get("subject") or "General"
        groups.setdefault(key, []).append(todo_row)

    named_subjects = sorted(
        (key for key in groups if key != "General"),
        key=str.casefold
    )
    ordered_subjects = named_subjects + (["General"] if "General" in groups else [])

    for subject_name in ordered_subjects:
        items = groups[subject_name]
        items.sort(key=lambda t: (bool(t.get("done")), t.get("id")))

        done_count = sum(1 for t in items if t.get("done"))

        with st.expander(f"{subject_name} ({done_count}/{len(items)})", expanded=True):
            for item in items:
                col_check, col_delete = st.columns([0.9, 0.1])

                with col_check:
                    checked = st.checkbox(
                        item["title"],
                        value=bool(item.get("done")),
                        key=f"todo_{item['id']}"
                    )
                    if item.get("notes"):
                        st.caption(item["notes"])

                with col_delete:
                    if st.button("✕", key=f"del_todo_{item['id']}"):
                        db.delete_todo(item["id"])
                        st.rerun()

                if checked != bool(item.get("done")):
                    db.set_todo_done(item["id"], checked)
                    st.rerun()
