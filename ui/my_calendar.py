import datetime
import time

import streamlit as st
from streamlit_calendar import calendar

from database import db
from ui.update_event import update_event


def my_calendar():
    calendar_options = {
        "selectable": True,
        "editable": False,
        "headerToolbar": {
            "left": "today prev,next",
            "center": "title",
            "right": "timeGridDay,timeGridWeek",
        },
        "slotMinTime": "08:00:00",
        "slotMaxTime": "20:00:00",
        "initialView": "timeGridWeek",
        "firstDay": 1,
        "height": "auto",
        "eventTimeFormat": {
            "hour": "2-digit",
            "minute": "2-digit",
            "hour12": False
        },
        # Lay simultaneous events out in clean side-by-side columns instead
        # of letting them partially cover each other.
        "slotEventOverlap": False,
        "nowIndicator": True,
        "dayMaxEvents": True
    }

    db.init_db()
    tasks_list = db.get_tasks()
    lectures_list = db.get_lectures()
    exercises_list = db.get_exercises()
    projects_list = db.get_projects()
    exams_list = db.get_exams()

    calendar_events = []

    for task in tasks_list:
        calendar_events.append({
            "title": task.get("title"),
            "allDay": bool(task.get("all_day")),
            "start": task.get("start"),
            "end": task.get("end"),
            "extendedProps": {
                "id": task.get("id"),
                "description": task.get("description"),
                "status": task.get("status"),
                "type": "task"
            },
            "display": "auto",
            "classNames": ["cal-event", "cal-task"]
        })

    for lecture in lectures_list:
        calendar_events.append({
            "title": lecture.get("course"),
            "allDay": bool(lecture.get("all_day")),
            "start": lecture.get("start"),
            "end": lecture.get("end"),
            "extendedProps": {
                "id": lecture.get("id"),
                "description": lecture.get("description"),
                "type": "lecture"
            },
            "display": "auto",
            "classNames": ["cal-event", "cal-lecture"]
        })

    for exercise in exercises_list:
        calendar_events.append({
            "title": exercise.get("course"),
            "allDay": bool(exercise.get("all_day")),
            "start": exercise.get("start"),
            "end": exercise.get("end"),
            "extendedProps": {
                "id": exercise.get("id"),
                "description": exercise.get("description"),
                "type": "exercise"
            },
            "display": "auto",
            "classNames": ["cal-event", "cal-exercise"]
        })

    for project in projects_list:
        calendar_events.append({
            "title": project.get("course"),
            "allDay": bool(project.get("all_day")),
            "start": project.get("start"),
            "end": project.get("end"),
            "extendedProps": {
                "id": project.get("id"),
                "description": project.get("description"),
                "type": "project"
            },
            "display": "auto",
            "classNames": ["cal-event", "cal-project"]
        })

    for exam in exams_list:
        calendar_events.append({
            "title": exam.get("course"),
            "allDay": bool(exam.get("all_day")),
            "start": exam.get("start"),
            "end": exam.get("end"),
            "extendedProps": {
                "id": exam.get("id"),
                "description": exam.get("description"),
                "type": "exam"
            },
            "display": "auto",
            "classNames": ["cal-event", "cal-exam"]
        })

    # Color tokens: a validated, colorblind-safe categorical palette
    # (fixed hue order) with a light-tint background + solid accent per
    # category, and dark-mode equivalents via prefers-color-scheme.
    custom_css = """
        .fc {
            --cal-ink: #1f2328;
            --cal-grid-line: #e8e9ec;
            --cal-weekend: #fafafb;

            --cal-task-accent: #2a78d6;
            --cal-task-bg: #eaf2fc;
            --cal-lecture-accent: #eb6834;
            --cal-lecture-bg: #fdece4;
            --cal-exercise-accent: #1baf7a;
            --cal-exercise-bg: #e6f7f0;
            --cal-project-accent: #eda100;
            --cal-project-bg: #fdf1dc;
            --cal-exam-accent: #e87ba4;
            --cal-exam-bg: #fceef3;

            --cal-surface: #ffffff;

            background: var(--cal-surface);
            color: var(--cal-ink);
        }

        @media (prefers-color-scheme: dark) {
            .fc {
                --cal-ink: #f2f2f0;
                --cal-surface: #1a1a19;
                --cal-grid-line: #302f2d;
                --cal-weekend: #201f1e;

                --cal-task-accent: #3987e5;
                --cal-task-bg: #1c2a3b;
                --cal-lecture-accent: #d95926;
                --cal-lecture-bg: #35251c;
                --cal-exercise-accent: #199e70;
                --cal-exercise-bg: #16302a;
                --cal-project-accent: #c98500;
                --cal-project-bg: #362a10;
                --cal-exam-accent: #d55181;
                --cal-exam-bg: #3a2430;

                background: var(--cal-surface);
            }
        }

        .fc-toolbar-title {
            font-size: 1.6rem;
            font-weight: 700;
            color: var(--cal-ink);
        }

        .fc-button-primary {
            background: transparent !important;
            border: 1px solid var(--cal-grid-line) !important;
            color: var(--cal-ink) !important;
            box-shadow: none !important;
            text-transform: capitalize !important;
        }

        .fc-button-primary:hover {
            background: var(--cal-weekend) !important;
        }

        .fc-button-primary.fc-button-active {
            background: var(--cal-ink) !important;
            color: var(--cal-surface) !important;
            border-color: var(--cal-ink) !important;
        }

        .fc-theme-standard td, .fc-theme-standard th {
            border-color: var(--cal-grid-line);
        }

        .fc-day-today {
            background: var(--cal-weekend) !important;
        }

        .fc-timegrid-now-indicator-line,
        .fc-timegrid-now-indicator-arrow {
            border-color: #e34948;
        }

        .fc-event-past {
            opacity: 0.65;
        }

        .fc-event-time {
            font-style: normal;
            font-weight: 600;
            opacity: 0.85;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .fc-event-title {
            font-weight: 600;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .cal-event {
            border: none !important;
            border-left: 3px solid transparent !important;
            border-radius: 6px !important;
            padding: 2px 6px !important;
            color: var(--cal-ink) !important;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.08);
            overflow: hidden;
        }

        .cal-event .fc-event-main-frame {
            overflow: hidden;
        }

        .cal-event .fc-event-main {
            color: var(--cal-ink);
        }

        .cal-task {
            background: var(--cal-task-bg) !important;
            border-left-color: var(--cal-task-accent) !important;
        }

        .cal-lecture {
            background: var(--cal-lecture-bg) !important;
            border-left-color: var(--cal-lecture-accent) !important;
        }

        .cal-exercise {
            background: var(--cal-exercise-bg) !important;
            border-left-color: var(--cal-exercise-accent) !important;
        }

        .cal-project {
            background: var(--cal-project-bg) !important;
            border-left-color: var(--cal-project-accent) !important;
        }

        .cal-exam {
            background: var(--cal-exam-bg) !important;
            border-left-color: var(--cal-exam-accent) !important;
        }
    """

    cal_state = calendar(
        events=calendar_events,
        options=calendar_options,
        custom_css=custom_css,
        key="calendar"
    )

    if cal_state and "eventClick" in cal_state:
        ev = cal_state["eventClick"]["event"]
        title = ev.get("title")
        props = ev.get("extendedProps", {}) or {}
        event_id_raw = props.get("id")
        event_id = int(event_id_raw) if event_id_raw is not None else None

        with st.container(border=True):
            st.markdown(f"**{title}**")

            start_raw = ev.get("start")
            if start_raw:
                start_dt = datetime.datetime.fromisoformat(start_raw.replace("Z", "+00:00"))

                if bool(ev.get("allDay")):
                    st.caption(start_dt.strftime("%a, %b %d, %Y"))
                else:
                    end_raw = ev.get("end")
                    if end_raw:
                        end_dt = datetime.datetime.fromisoformat(end_raw.replace("Z", "+00:00"))
                        st.caption(
                            f"{start_dt.strftime('%a, %b %d, %Y')} · "
                            f"{start_dt.strftime('%H:%M')}–{end_dt.strftime('%H:%M')}"
                        )
                    else:
                        st.caption(f"{start_dt.strftime('%a, %b %d, %Y')} · {start_dt.strftime('%H:%M')}")

            if props.get("description"):
                st.write(props.get("description"))

            if props.get("status"):
                st.write(f"Status: {props.get('status')}")

            update_event_toggle = st.toggle(
                label="Update event?",
                value=False,
                key="update_event"
            )
            
            if update_event_toggle:
                update_event(ev)
            else:
                if st.button(label="DELETE", type="primary"):
                    if event_id is None:
                        st.error("Delete failed (missing id)")
                        return
                    
                    if props.get("type") == "task":
                        db.delete_task(task_id=event_id)
                        st.success("Task deleted")
                        time.sleep(1)
                        st.rerun()
                    elif props.get("type") == "lecture":
                        db.delete_lecture(lecture_id=event_id)
                        st.success("Lecture deleted")
                        time.sleep(1)
                        st.rerun()
                    elif props.get("type") == "exercise":
                        db.delete_exercise(exercise_id=event_id)
                        st.success("Exercise deleted")
                        time.sleep(1)
                        st.rerun()
                    elif props.get("type") == "project":
                        db.delete_project(project_id=event_id)
                        st.success("Project deleted")
                        time.sleep(1)
                        st.rerun()
                    elif props.get("type") == "exam":
                        db.delete_exam(exam_id=event_id)
                        st.success("Exam deleted")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Delete failed")