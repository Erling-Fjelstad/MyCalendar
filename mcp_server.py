from datetime import datetime

from mcp.server.fastmcp import FastMCP

from database import db
from models.task import Task
from models.lecture import Lecture
from models.exercise import Exercise
from models.project import Project
from models.exam import Exam
from models.todo import Todo


mcp = FastMCP("myCalendarMCP")

db.init_db()

@mcp.tool()
def get_tasks_tool() -> list[dict]:
    """Get all tasks from the database."""
    try:
        return db.get_tasks()
    except Exception as e:
        return [{"error": str(e)}]

@mcp.tool()
def get_lectures_tool() -> list[dict]:
    """Get all lectures from the database."""
    try:
        return db.get_lectures()
    except Exception as e:
        return [{"error": str(e)}]

@mcp.tool()
def get_exercises_tool() -> list[dict]:
    """Get all exercises from the database."""
    try:
        return db.get_exercises()
    except Exception as e:
        return [{"error": str(e)}]

@mcp.tool()
def get_projects_tool() -> list[dict]:
    """Get all projects from the database."""
    try:
        return db.get_projects()
    except Exception as e:
        return [{"error": str(e)}]

@mcp.tool()
def get_exams_tool() -> list[dict]:
    """Get all exams from the database."""
    try:
        return db.get_exams()
    except Exception as e:
        return [{"error": str(e)}]

@mcp.tool()
def get_todos_tool(date: str | None = None) -> list[dict]:
    """Get todos (checklist items) from the database, across all subjects.

    Todos belong to a week (Monday-Sunday), not a specific date.

    Args:
        date (str, optional): Any date in ISO format (e.g., "2025-08-26") that
            falls within the week you want todos for. If omitted, todos from
            all weeks are returned.
    """
    try:
        if date is None:
            return db.get_todos()

        target_date = datetime.fromisoformat(date).date()
        return db.get_todos(week_start=db.week_start(target_date))
    except Exception as e:
        return [{"error": str(e)}]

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
    """

    try:
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)

        if end_dt <= start_dt:
            return {"error": "End time must be after start time"}

        task = Task(
            title=title,
            description=description,
            all_day=all_day,
            start=start_dt,
            end=end_dt,
            status=status
        )

        db.insert_task(task)

        return {"message": "Task inserted successfully."}
    except Exception as e:
        return {"error": str(e)}
    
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
    """

    try:
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)

        if end_dt <= start_dt:
            return {"error": "End time must be after start time"}

        lecture = Lecture(
            course=course,
            description=description,
            all_day=all_day,
            start=start_dt,
            end=end_dt
        )      

        db.insert_lecture(lecture)

        return {"message": "Lecture inserted successfully."}
    except Exception as e:
        return {"error": str(e)}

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
        description (str): The description of the lecture.
        all_day (bool): Whether the exercise is an all-day event.
        start (str): The start time in ISO format (e.g., "2025-08-26T14:30:00").
        end (str): The end time in ISO format (e.g., "2025-08-26T16:00:00").
    """

    try:
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)

        if end_dt <= start_dt:
            return {"error": "End time must be after start time"}

        exercise = Exercise(
            course=course,
            description=description,
            all_day=all_day,
            start=start_dt,
            end=end_dt
        )      

        db.insert_exercise(exercise)

        return {"message": "Exercise inserted successfully."}
    except Exception as e:
        return {"error": str(e)}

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
    """

    try:
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)

        if end_dt <= start_dt:
            return {"error": "End time must be after start time"}

        project = Project(
            course=course,
            description=description,
            all_day=all_day,
            start=start_dt,
            end=end_dt
        )

        db.insert_project(project)

        return {"message": "Project inserted successfully."}
    except Exception as e:
        return {"error": str(e)}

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
    """

    try:
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)

        if end_dt <= start_dt:
            return {"error": "End time must be after start time"}

        exam = Exam(
            course=course,
            description=description,
            all_day=all_day,
            start=start_dt,
            end=end_dt
        )

        db.insert_exam(exam)

        return {"message": "Exam inserted successfully."}
    except Exception as e:
        return {"error": str(e)}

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
    """

    try:
        if not title.strip():
            return {"error": "Title cannot be empty"}

        target_date = datetime.fromisoformat(date).date() if date else datetime.now().date()

        todo = Todo(
            subject=subject.strip(),
            title=title.strip(),
            notes=notes.strip(),
            week_start=db.week_start(target_date)
        )

        db.insert_todo(todo)

        return {"message": "Todo inserted successfully."}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def set_todo_done_tool(todo_id: int, done: bool) -> dict:
    """Mark a todo as done or not done.

    Args:
        todo_id (int): The ID of the todo to update.
        done (bool): True to mark it as completed, False to mark it as not completed.
    """
    try:
        db.set_todo_done(todo_id, done)
        return {"message": "Todo updated successfully"}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def delete_task_tool(task_id: int) -> dict:
    """Delete a task from the database by its ID.

    Args:
        task_id (int): The ID of the task to delete.

    Note:
        This action is irreversible.
        Always double-check the task ID before deleting, by retrieving the task details first.
    """
    try:
        db.delete_task(task_id)
        return {"message": "Task deleted successfully"}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def delete_lecture_tool(lecture_id: int) -> dict:
    """Delete a lecture from the database by its ID.

    Args:
        lecture_id (int): The ID of the lecture to delete.

    Note:
        This action is irreversible.
        Always double-check the lecture ID before deleting, by retrieving the lecture details first.
    """
    try:
        db.delete_lecture(lecture_id)
        return {"message": "Lecture deleted successfully"}
    except Exception as e:
        return {"error": str(e)}
    
@mcp.tool()
def delete_exercise_tool(exercise_id: int) -> dict:
    """Delete a exercise from the database by its ID.

    Args:
        exercise_id (int): The ID of the exercise to delete.

    Note:
        This action is irreversible.
        Always double-check the exercise ID before deleting, by retrieving the exercise details first.
    """
    try:
        db.delete_exercise(exercise_id)
        return {"message": "Exercise deleted successfully"}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def delete_project_tool(project_id: int) -> dict:
    """Delete a project from the database by its ID.

    Args:
        project_id (int): The ID of the project to delete.

    Note:
        This action is irreversible.
        Always double-check the project ID before deleting, by retrieving the project details first.
    """
    try:
        db.delete_project(project_id)
        return {"message": "Project deleted successfully"}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def delete_exam_tool(exam_id: int) -> dict:
    """Delete an exam from the database by its ID.

    Args:
        exam_id (int): The ID of the exam to delete.

    Note:
        This action is irreversible.
        Always double-check the exam ID before deleting, by retrieving the exam details first.
    """
    try:
        db.delete_exam(exam_id)
        return {"message": "Exam deleted successfully"}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def delete_todo_tool(todo_id: int) -> dict:
    """Delete a todo from the database by its ID.

    Args:
        todo_id (int): The ID of the todo to delete.

    Note:
        This action is irreversible.
        Always double-check the todo ID before deleting, by retrieving the todo details first.
    """
    try:
        db.delete_todo(todo_id)
        return {"message": "Todo deleted successfully"}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    mcp.run(transport="stdio")