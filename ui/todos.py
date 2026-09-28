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

    known_subjects = db.get_todo_subjects()

    add_todo_toggle = st.toggle(
        label="Add to-do?",
        value=False,
        key="add_todo_toggle"
    )

    if add_todo_toggle:
        subject = st.selectbox(
            label="Subject (optional):",
            options=known_subjects,
            index=None,
            placeholder="e.g. Math, Physics ...",
            accept_new_options=True,
            key="todo_subject_input"
        ) or ""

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

    next_week_start_iso = (monday + timedelta(weeks=1)).isoformat()

    for subject_name in ordered_subjects:
        items = groups[subject_name]
        items.sort(key=lambda t: (bool(t.get("done")), (t.get("title") or "").casefold()))

        done_count = sum(1 for t in items if t.get("done"))

        with st.expander(f"{subject_name} ({done_count}/{len(items)})", expanded=True):
            for item in items:
                col_check, col_edit, col_forward, col_delete = st.columns(
                    [0.82, 0.06, 0.06, 0.06], gap="small"
                )

                with col_check:
                    checked = st.checkbox(
                        item["title"],
                        value=bool(item.get("done")),
                        key=f"todo_{item['id']}"
                    )
                    if item.get("notes"):
                        st.caption(item["notes"])

                with col_edit:
                    if st.button(
                        "✎", key=f"edit_todo_{item['id']}", help="Edit",
                        use_container_width=True
                    ):
                        currently_editing = st.session_state.get("editing_todo_id")
                        st.session_state.editing_todo_id = (
                            None if currently_editing == item["id"] else item["id"]
                        )

                with col_forward:
                    if st.button(
                        "→", key=f"next_todo_{item['id']}", help="Copy to next week",
                        use_container_width=True
                    ):
                        next_todo = Todo(
                            subject=item.get("subject") or "",
                            title=item["title"],
                            notes=item.get("notes") or "",
                            week_start=next_week_start_iso
                        )
                        db.insert_todo(next_todo)
                        st.rerun()

                with col_delete:
                    if st.button(
                        "✕", key=f"del_todo_{item['id']}", help="Delete",
                        use_container_width=True
                    ):
                        db.delete_todo(item["id"])
                        st.rerun()

                if checked != bool(item.get("done")):
                    db.set_todo_done(item["id"], checked)
                    st.rerun()

                if st.session_state.get("editing_todo_id") == item["id"]:
                    current_subject = item.get("subject") or ""
                    subject_index = (
                        known_subjects.index(current_subject)
                        if current_subject in known_subjects else None
                    )
                    edit_subject = st.selectbox(
                        label="Subject:",
                        options=known_subjects,
                        index=subject_index,
                        placeholder="e.g. Math, Physics ...",
                        accept_new_options=True,
                        key=f"edit_subject_{item['id']}"
                    ) or ""
                    edit_title = st.text_input(
                        label="To-do:",
                        value=item["title"],
                        key=f"edit_title_{item['id']}"
                    )
                    edit_notes = st.text_input(
                        label="Notes:",
                        value=item.get("notes") or "",
                        key=f"edit_notes_{item['id']}"
                    )

                    save_col, cancel_col = st.columns(2, gap="small")

                    with save_col:
                        if st.button(
                            "Save", key=f"save_todo_{item['id']}", type="primary",
                            use_container_width=True
                        ):
                            if not edit_title.strip():
                                st.error("Please enter what needs to be done")
                            else:
                                db.update_todo(
                                    item["id"],
                                    edit_subject.strip(),
                                    edit_title.strip(),
                                    edit_notes.strip()
                                )
                                st.session_state.editing_todo_id = None
                                st.rerun()

                    with cancel_col:
                        if st.button(
                            "Cancel", key=f"cancel_todo_{item['id']}",
                            use_container_width=True
                        ):
                            st.session_state.editing_todo_id = None
                            st.rerun()

                    st.divider()
