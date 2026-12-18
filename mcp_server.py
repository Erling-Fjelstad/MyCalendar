import json
from collections.abc import Callable
from datetime import date as Date, datetime
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from database import db
from models.task import Task
from models.lecture import Lecture
from models.exercise import Exercise
from models.project import Project
from models.exam import Exam
from models.todo import Todo


mcp = FastMCP("myCalendarMCP")

db.init_db()


# Tool results and errors
#
# FastMCP turns a returned list into one content block PER ITEM, and some
# clients drop everything after the first 100 blocks. The get_* tools therefore
# return a single dict, which FastMCP sends as exactly one JSON text block.
# Errors are raised rather than returned, so the client receives them as a
# tool error (isError: true) instead of a normal-looking result.

def _listing(items: list[dict]) -> dict:
    return {"count": len(items), "items": items}

def _parse_date_arg(name: str, value: str | None) -> Date | None:
    if value is None or not value.strip():
        return None
    try:
        return datetime.fromisoformat(value.strip()).date()
    except ValueError:
        raise ToolError(
            f"Invalid {name} {value!r}: expected an ISO date such as '2027-01-01'."
        ) from None

def _date_range(start_date: str | None, end_date: str | None) -> tuple[Date | None, Date | None]:
    start = _parse_date_arg("start_date", start_date)
    end = _parse_date_arg("end_date", end_date)
    if start and end and start > end:
        raise ToolError(f"start_date ({start}) must be on or before end_date ({end}).")
    return start, end

def _insert_and_verify(kind: str, table: str, item: Any, insert: Callable[[Any], int | None]) -> dict:
    """Insert `item`, then read the row back on a fresh connection so success
    is only reported for a row that was actually committed."""
    new_id = insert(item)

    if new_id is None:
        # INSERT OR IGNORE skipped the row. Find the record it clashed with.
        existing = db.find_duplicate(table, item)
        if existing is not None:
            *rest, last = db.UNIQUE_KEYS[table]
            keys = f"{', '.join(rest)} and {last}"
            raise ToolError(
                f"{kind} was NOT inserted: a {kind.lower()} with the same {keys} "
                f"already exists (id={existing['id']}). "
                f"Existing record: {json.dumps(existing)}"
            )
        raise ToolError(f"{kind} was NOT inserted: the database ignored the insert.")

    row = db.get_by_id(table, new_id)
    if row is None:
        raise ToolError(
            f"{kind} insert returned id={new_id}, but that row could not be read "
            f"back, so it was not saved."
        )
    return {"message": f"{kind} inserted successfully.", "item": row}

def _require_row(found: bool, kind: str, row_id: int, action: str, get_tool: str) -> None:
    """Raise if an update/delete matched no row, i.e. the id doesn't exist."""
    if not found:
        raise ToolError(
            f"No {kind} with id={row_id} exists, so nothing was {action}. "
            f"Use {get_tool} to find the correct id."
        )

def _parse_start_end(start: str, end: str) -> tuple[datetime, datetime]:
    start_dt = datetime.fromisoformat(start)
    end_dt = datetime.fromisoformat(end)
    if end_dt <= start_dt:
        raise ToolError("End time must be after start time")
    return start_dt, end_dt


DATE_RANGE_HELP = """
    Args:
        start_date (str, optional): ISO date, e.g. "2027-01-01". Only return
            {kinds} that have not ended before this day starts. Omit for no
            lower bound.
        end_date (str, optional): ISO date, e.g. "2027-01-31", inclusive. Only
            return {kinds} that start on or before this day. Omit for no upper
            bound.

    An item is included if any part of it overlaps the range, including one
    that begins before start_date and continues into it. Give the same date
    for both to get one day. Omit both to get every {kind} in the database.

    Returns:
        A single JSON object {{"count": N, "items": [...]}}. Each item has its
        database "id" (use it with {delete_tool}), {fields}.
"""

EVENT_FIELDS = '"course", "description", "all_day" (0/1), "start", "end" and "created_at"'

def _doc(summary: str, kind: str, kinds: str, delete_tool: str, fields: str = EVENT_FIELDS):
    """Attach a docstring describing the date-range parameters."""
    def decorate(fn):
        fn.__doc__ = summary + "\n" + DATE_RANGE_HELP.format(
            kind=kind, kinds=kinds, delete_tool=delete_tool, fields=fields
        )
        return fn
    return decorate


@mcp.tool()
@_doc("Get tasks from the database, optionally limited to a date range.",
      "task", "tasks", "delete_task_tool",
      fields='"title", "description", "all_day" (0/1), "start", "end", "status" and "created_at"')
def get_tasks_tool(start_date: str | None = None, end_date: str | None = None) -> dict:
    return _listing(db.get_tasks(*_date_range(start_date, end_date)))

@mcp.tool()
@_doc("Get lectures from the database, optionally limited to a date range.",
      "lecture", "lectures", "delete_lecture_tool")
def get_lectures_tool(start_date: str | None = None, end_date: str | None = None) -> dict:
    return _listing(db.get_lectures(*_date_range(start_date, end_date)))

@mcp.tool()
@_doc("Get exercises from the database, optionally limited to a date range.",
      "exercise", "exercises", "delete_exercise_tool")
def get_exercises_tool(start_date: str | None = None, end_date: str | None = None) -> dict:
    return _listing(db.get_exercises(*_date_range(start_date, end_date)))

@mcp.tool()
@_doc("Get projects from the database, optionally limited to a date range.",
      "project", "projects", "delete_project_tool")
def get_projects_tool(start_date: str | None = None, end_date: str | None = None) -> dict:
    return _listing(db.get_projects(*_date_range(start_date, end_date)))

@mcp.tool()
@_doc("Get exams from the database, optionally limited to a date range.",
      "exam", "exams", "delete_exam_tool")
def get_exams_tool(start_date: str | None = None, end_date: str | None = None) -> dict:
    return _listing(db.get_exams(*_date_range(start_date, end_date)))

@mcp.tool()
def get_todos_tool(date: str | None = None) -> dict:
    """Get todos (checklist items) from the database, across all subjects.

    Todos belong to a week (Monday-Sunday), not a specific date.

    Args:
        date (str, optional): Any date in ISO format (e.g., "2025-08-26") that
            falls within the week you want todos for. If omitted, todos from
            all weeks are returned.

    Returns:
        A single JSON object {"count": N, "items": [...]}. Each item has its
        database "id" (use it with set_todo_done_tool / delete_todo_tool),
        "subject", "title", "notes", "week_start", "done" (0/1) and "created_at".
    """
    target_date = _parse_date_arg("date", date)
    if target_date is None:
        return _listing(db.get_todos())
    return _listing(db.get_todos(week_start=db.week_start(target_date)))

@mcp.tool()
def insert_task_tool(
    title: str,
    description: str,
    all_day: bool,
    start: str,
    end: str,
    status: str = "Todo"
) -> dict:
    """Insert a new task into the database.

    Args:
        title (str): The title of the task.
        description (str): The description of the task.
        all_day (bool): Whether the task is an all-day event.
        start (str): The start time in ISO format (e.g., "2025-08-26T14:30:00").
        end (str): The end time in ISO format (e.g., "2025-08-26T16:00:00").
        status (str): The status of the task, either "Todo", "In progress", or "Done" (default is "Todo").

    Returns:
        {"message": ..., "item": {...}} where item is the saved task as read
        back from the database, including its "id". Fails with an error (and
        inserts nothing) if a task with the same title, start and end already
        exists; the error names the existing task's id.
    """
    start_dt, end_dt = _parse_start_end(start, end)
    task = Task(
        title=title,
        description=description,
        all_day=all_day,
        start=start_dt,
        end=end_dt,
        status=status
    )
    return _insert_and_verify("Task", "tasks", task, db.insert_task)

@mcp.tool()
def insert_lecture_tool(
    course: str,
    description: str,
    all_day: bool,
    start: str,
    end: str
) -> dict:
    """Insert a new lecture into the database.

    Args:
        course (str): The name of the course.
        description (str): The description of the lecture.
        all_day (bool): Whether the lecture is an all-day event.
        start (str): The start time in ISO format (e.g., "2025-08-26T14:30:00").
        end (str): The end time in ISO format (e.g., "2025-08-26T16:00:00").

    Returns:
        {"message": ..., "item": {...}} where item is the saved lecture as read
        back from the database, including its "id". Fails with an error (and
        inserts nothing) if a lecture with the same course, start and end
        already exists; the error names the existing lecture's id.
    """
    start_dt, end_dt = _parse_start_end(start, end)
    lecture = Lecture(
        course=course,
        description=description,
        all_day=all_day,
        start=start_dt,
        end=end_dt
    )
    return _insert_and_verify("Lecture", "lectures", lecture, db.insert_lecture)

@mcp.tool()
def insert_exercise_tool(
    course: str,
    description: str,
    all_day: bool,
    start: str,
    end: str
) -> dict:
    """Insert a new exercise into the database.

    Args:
        course (str): The name of the course.
        description (str): The description of the exercise.
        all_day (bool): Whether the exercise is an all-day event.
        start (str): The start time in ISO format (e.g., "2025-08-26T14:30:00").
        end (str): The end time in ISO format (e.g., "2025-08-26T16:00:00").

    Returns:
        {"message": ..., "item": {...}} where item is the saved exercise as
        read back from the database, including its "id". Fails with an error
        (and inserts nothing) if an exercise with the same course, start and
        end already exists; the error names the existing exercise's id.
    """
    start_dt, end_dt = _parse_start_end(start, end)
    exercise = Exercise(
        course=course,
        description=description,
        all_day=all_day,
        start=start_dt,
        end=end_dt
    )
    return _insert_and_verify("Exercise", "exercises", exercise, db.insert_exercise)

@mcp.tool()
def insert_project_tool(
    course: str,
    description: str,
    all_day: bool,
    start: str,
    end: str
) -> dict:
    """Insert a new project into the database.

    Args:
        course (str): The name of the course.
        description (str): The description of the project.
        all_day (bool): Whether the project is an all-day event.
        start (str): The start time in ISO format (e.g., "2025-08-26T14:30:00").
        end (str): The end time in ISO format (e.g., "2025-08-26T16:00:00").

    Returns:
        {"message": ..., "item": {...}} where item is the saved project as read
        back from the database, including its "id". Fails with an error (and
        inserts nothing) if a project with the same course, start and end
        already exists; the error names the existing project's id.
    """
    start_dt, end_dt = _parse_start_end(start, end)
    project = Project(
        course=course,
        description=description,
        all_day=all_day,
        start=start_dt,
        end=end_dt
    )
    return _insert_and_verify("Project", "projects", project, db.insert_project)

@mcp.tool()
def insert_exam_tool(
    course: str,
    description: str,
    all_day: bool,
    start: str,
    end: str
) -> dict:
    """Insert a new exam into the database.

    Args:
        course (str): The name of the course.
        description (str): The description of the exam.
        all_day (bool): Whether the exam is an all-day event.
        start (str): The start time in ISO format (e.g., "2025-08-26T14:30:00").
        end (str): The end time in ISO format (e.g., "2025-08-26T16:00:00").

    Returns:
        {"message": ..., "item": {...}} where item is the saved exam as read
        back from the database, including its "id". Fails with an error (and
        inserts nothing) if an exam with the same course, start and end
        already exists; the error names the existing exam's id.
    """
    start_dt, end_dt = _parse_start_end(start, end)
    exam = Exam(
        course=course,
        description=description,
        all_day=all_day,
        start=start_dt,
        end=end_dt
    )
    return _insert_and_verify("Exam", "exams", exam, db.insert_exam)

@mcp.tool()
def insert_todo_tool(
    title: str,
    subject: str = "",
    notes: str = "",
    date: str | None = None
) -> dict:
    """Insert a new todo (checklist item) into the database.

    Todos belong to a week (Monday-Sunday), not a specific date.

    Args:
        title (str): What needs to be done.
        subject (str): The subject/course this todo belongs to (e.g. "Math").
            Leave empty for a general todo not tied to any subject.
        notes (str): Optional extra details about the todo.
        date (str, optional): Any date in ISO format (e.g., "2025-08-26") that
            falls within the week this todo should belong to. Defaults to
            today's week if omitted (e.g. pass a date two weeks from today
            to add a todo for that future week).

    Returns:
        {"message": ..., "item": {...}} where item is the saved todo as read
        back from the database, including its "id". Fails with an error (and
        inserts nothing) if a todo with the same subject and title already
        exists in that week; the error names the existing todo's id.
    """
    if not title.strip():
        raise ToolError("Title cannot be empty")

    target_date = _parse_date_arg("date", date) or datetime.now().date()

    todo = Todo(
        subject=subject.strip(),
        title=title.strip(),
        notes=notes.strip(),
        week_start=db.week_start(target_date)
    )
    return _insert_and_verify("Todo", "todos", todo, db.insert_todo)

@mcp.tool()
def set_todo_done_tool(todo_id: int, done: bool) -> dict:
    """Mark a todo as done or not done.

    Args:
        todo_id (int): The ID of the todo to update.
        done (bool): True to mark it as completed, False to mark it as not completed.

    Fails with an error (and changes nothing) if no todo has this ID.
    """
    _require_row(db.set_todo_done(todo_id, done), "todo", todo_id, "updated", "get_todos_tool")
    return {"message": "Todo updated successfully"}

@mcp.tool()
def delete_task_tool(task_id: int) -> dict:
    """Delete a task from the database by its ID.

    Args:
        task_id (int): The ID of the task to delete.

    Note:
        This action is irreversible.
        Always double-check the task ID before deleting, by retrieving the task details first.
        Fails with an error (and deletes nothing) if no task has this ID.
    """
    _require_row(db.delete_task(task_id), "task", task_id, "deleted", "get_tasks_tool")
    return {"message": "Task deleted successfully"}

@mcp.tool()
def delete_lecture_tool(lecture_id: int) -> dict:
    """Delete a lecture from the database by its ID.

    Args:
        lecture_id (int): The ID of the lecture to delete.

    Note:
        This action is irreversible.
        Always double-check the lecture ID before deleting, by retrieving the lecture details first.
        Fails with an error (and deletes nothing) if no lecture has this ID.
    """
    _require_row(db.delete_lecture(lecture_id), "lecture", lecture_id, "deleted", "get_lectures_tool")
    return {"message": "Lecture deleted successfully"}

@mcp.tool()
def delete_exercise_tool(exercise_id: int) -> dict:
    """Delete an exercise from the database by its ID.

    Args:
        exercise_id (int): The ID of the exercise to delete.

    Note:
        This action is irreversible.
        Always double-check the exercise ID before deleting, by retrieving the exercise details first.
        Fails with an error (and deletes nothing) if no exercise has this ID.
    """
    _require_row(db.delete_exercise(exercise_id), "exercise", exercise_id, "deleted", "get_exercises_tool")
    return {"message": "Exercise deleted successfully"}

@mcp.tool()
def delete_project_tool(project_id: int) -> dict:
    """Delete a project from the database by its ID.

    Args:
        project_id (int): The ID of the project to delete.

    Note:
        This action is irreversible.
        Always double-check the project ID before deleting, by retrieving the project details first.
        Fails with an error (and deletes nothing) if no project has this ID.
    """
    _require_row(db.delete_project(project_id), "project", project_id, "deleted", "get_projects_tool")
    return {"message": "Project deleted successfully"}

@mcp.tool()
def delete_exam_tool(exam_id: int) -> dict:
    """Delete an exam from the database by its ID.

    Args:
        exam_id (int): The ID of the exam to delete.

    Note:
        This action is irreversible.
        Always double-check the exam ID before deleting, by retrieving the exam details first.
        Fails with an error (and deletes nothing) if no exam has this ID.
    """
    _require_row(db.delete_exam(exam_id), "exam", exam_id, "deleted", "get_exams_tool")
    return {"message": "Exam deleted successfully"}

@mcp.tool()
def delete_todo_tool(todo_id: int) -> dict:
    """Delete a todo from the database by its ID.

    Args:
        todo_id (int): The ID of the todo to delete.

    Note:
        This action is irreversible.
        Always double-check the todo ID before deleting, by retrieving the todo details first.
        Fails with an error (and deletes nothing) if no todo has this ID.
    """
    _require_row(db.delete_todo(todo_id), "todo", todo_id, "deleted", "get_todos_tool")
    return {"message": "Todo deleted successfully"}

if __name__ == "__main__":
    mcp.run(transport="stdio")