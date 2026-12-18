import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any

from models.task import Task
from models.lecture import Lecture
from models.exercise import Exercise
from models.project import Project
from models.exam import Exam
from models.todo import Todo


# Anchor the database to the project root instead of the current working
# directory, so every launcher (Streamlit, the MCP server, ...) uses the same
# file. MYCALENDAR_DB can point at another file, e.g. a copy for testing.
DB_PATH = Path(
    os.environ.get("MYCALENDAR_DB")
    or Path(__file__).resolve().parent.parent / "mycalendar.db"
).expanduser()

# Columns of each table's UNIQUE constraint. Inserts use INSERT OR IGNORE, so a
# row clashing on these columns is silently skipped by SQLite.
UNIQUE_KEYS: dict[str, tuple[str, ...]] = {
    "tasks": ("title", "start", "end"),
    "lectures": ("course", "start", "end"),
    "exercises": ("course", "start", "end"),
    "projects": ("course", "start", "end"),
    "exams": ("course", "start", "end"),
    "todos": ("subject", "title", "week_start"),
}


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Open a connection that commits on success, rolls back on error and is
    always closed. Every call gets its own connection; none are shared."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def _iso(value: Any) -> Any:
    return value.isoformat() if isinstance(value, (datetime, date)) else value


def _check_table(table: str) -> None:
    if table not in UNIQUE_KEYS:
        raise ValueError(f"Unknown table: {table!r}")


def _inserted_id(cur: sqlite3.Cursor) -> int | None:
    """Id of the row just inserted, or None if INSERT OR IGNORE skipped it."""
    return cur.lastrowid if cur.rowcount == 1 else None


def get_by_id(table: str, row_id: int) -> dict | None:
    """Return one row as a dict, or None if no row has that id."""
    _check_table(table)
    with get_connection() as conn:
        row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()
        return dict(row) if row else None


def find_duplicate(table: str, item: Any) -> dict | None:
    """Return the existing row that has the same UNIQUE-key values as `item`
    (a model object), i.e. the row that would make an insert of it be ignored."""
    _check_table(table)
    cols = UNIQUE_KEYS[table]
    where = " AND ".join(f'"{c}" = ?' for c in cols)
    values = tuple(_iso(getattr(item, c)) for c in cols)
    with get_connection() as conn:
        row = conn.execute(f"SELECT * FROM {table} WHERE {where}", values).fetchone()
        return dict(row) if row else None

def week_start(d: date) -> str:
    """Return the ISO date (YYYY-MM-DD) of the Monday of the week containing d."""
    monday = d - timedelta(days=d.weekday())
    return monday.isoformat()

def init_db():
    with get_connection() as conn:
        cur = conn.cursor()

        # Migrate a pre-week-aware todos table (created before this column
        # existed) by rebuilding it, since it was still empty in practice.
        cur.execute("PRAGMA table_info(todos)")
        existing_todo_cols = {row[1] for row in cur.fetchall()}
        if existing_todo_cols and "week_start" not in existing_todo_cols:
            cur.execute("SELECT COUNT(*) FROM todos")
            if cur.fetchone()[0] == 0:
                cur.execute("DROP TABLE todos")
            else:
                cur.execute("ALTER TABLE todos ADD COLUMN week_start TEXT NOT NULL DEFAULT ''")

        cur.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL, 
                description TEXT NOT NULL,
                all_day INTEGER NOT NULL, 
                start TEXT NOT NULL, 
                end TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(title, start, end) 
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS lectures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course TEXT NOT NULL,
                description TEXT NOT NULL,
                all_day INTEGER NOT NULL, 
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(course, start, end)
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS exercises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course TEXT NOT NULL,
                description TEXT NOT NULL,
                all_day INTEGER NOT NULL, 
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(course, start, end)
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course TEXT NOT NULL,
                description TEXT NOT NULL,
                all_day INTEGER NOT NULL,
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(course, start, end)
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course TEXT NOT NULL,
                description TEXT NOT NULL,
                all_day INTEGER NOT NULL,
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(course, start, end)
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                title TEXT NOT NULL,
                notes TEXT NOT NULL,
                week_start TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(subject, title, week_start)
            );
        """)

# The insert_* functions return the new row's id, or None when the row was not
# inserted because one with the same UNIQUE-key values already exists.

def insert_task(t: Task) -> int | None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO tasks (title, description, all_day, start, end, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            t.title,
            t.description,
            t.all_day,
            _iso(t.start),
            _iso(t.end),
            t.status
        ))
        return _inserted_id(cur)

def insert_lecture(l: Lecture) -> int | None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO lectures (course, description, all_day, start, end)
            VALUES (?, ?, ?, ?, ?)
        """, (
            l.course,
            l.description,
            l.all_day,
            _iso(l.start),
            _iso(l.end)
        ))
        return _inserted_id(cur)

def insert_exercise(e: Exercise) -> int | None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO exercises (course, description, all_day, start, end)
            VALUES (?, ?, ?, ?, ?)
        """, (
            e.course,
            e.description,
            e.all_day,
            _iso(e.start),
            _iso(e.end)
        ))
        return _inserted_id(cur)

def insert_project(p: Project) -> int | None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO projects (course, description, all_day, start, end)
            VALUES (?, ?, ?, ?, ?)
        """, (
            p.course,
            p.description,
            p.all_day,
            _iso(p.start),
            _iso(p.end)
        ))
        return _inserted_id(cur)

def insert_exam(e: Exam) -> int | None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO exams (course, description, all_day, start, end)
            VALUES (?, ?, ?, ?, ?)
        """, (
            e.course,
            e.description,
            e.all_day,
            _iso(e.start),
            _iso(e.end)
        ))
        return _inserted_id(cur)

def insert_todo(t: Todo) -> int | None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO todos (subject, title, notes, week_start, done)
            VALUES (?, ?, ?, ?, ?)
        """, (
            t.subject,
            t.title,
            t.notes,
            t.week_start,
            int(t.done)
        ))
        return _inserted_id(cur)

def _parse_stored_datetime(value: Any) -> datetime | None:
    """Parse a stored start/end value; timezone info is dropped so naive and
    aware values compare by wall-clock time. Returns None if unparseable."""
    try:
        dt = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return dt.replace(tzinfo=None)

def _overlaps(row: dict, range_start: datetime | None, range_end: datetime | None) -> bool:
    """True if the event [start, end] overlaps [range_start, range_end).
    Rows whose dates can't be parsed are kept rather than silently hidden."""
    start = _parse_stored_datetime(row["start"])
    end = _parse_stored_datetime(row["end"])
    if start is None or end is None:
        return True
    if range_end is not None and start >= range_end:
        return False
    if range_start is not None and start < range_start and end <= range_start:
        return False
    return True

def _get_events(table: str, start_date: date | None, end_date: date | None) -> list[dict]:
    """All rows of an event table, optionally limited to events that overlap
    the whole days start_date..end_date (both inclusive, both optional)."""
    _check_table(table)
    with get_connection() as conn:
        rows = [dict(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY id")]

    if start_date is None and end_date is None:
        return rows

    range_start = datetime.combine(start_date, time.min) if start_date else None
    range_end = datetime.combine(end_date + timedelta(days=1), time.min) if end_date else None
    return [r for r in rows if _overlaps(r, range_start, range_end)]

def get_tasks(start_date: date | None = None, end_date: date | None = None) -> list[dict]:
    return _get_events("tasks", start_date, end_date)

def get_lectures(start_date: date | None = None, end_date: date | None = None) -> list[dict]:
    return _get_events("lectures", start_date, end_date)

def get_exercises(start_date: date | None = None, end_date: date | None = None) -> list[dict]:
    return _get_events("exercises", start_date, end_date)

def get_projects(start_date: date | None = None, end_date: date | None = None) -> list[dict]:
    return _get_events("projects", start_date, end_date)

def get_exams(start_date: date | None = None, end_date: date | None = None) -> list[dict]:
    return _get_events("exams", start_date, end_date)

def get_todos(week_start: str | None = None) -> list[dict]:
    with get_connection() as conn:
        cur = conn.cursor()
        if week_start is None:
            rows = cur.execute("SELECT * FROM todos").fetchall()
        else:
            rows = cur.execute(
                "SELECT * FROM todos WHERE week_start = ?",
                (week_start,)
            ).fetchall()
        return [dict(r) for r in rows]

def get_todo_subjects() -> list[str]:
    """Distinct, non-empty subjects used on any past to-do, alphabetically."""
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute(
            "SELECT DISTINCT subject FROM todos WHERE TRIM(subject) != ''"
        ).fetchall()
        return sorted((r[0] for r in rows), key=str.casefold)

def get_tasks_as_objects() -> list[Task]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM tasks").fetchall()
        tasks = []

        for row in rows:
            tasks.append(Task(
                title=row["title"],
                description=row["description"],
                all_day=bool(row["all_day"]),
                start=datetime.fromisoformat(row["start"]),
                end=datetime.fromisoformat(row["end"]),
                status=row["status"]
            ))

        return tasks
        

def get_lectures_as_objects() -> list[Lecture]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM lectures").fetchall()
        lectures = []

        for row in rows:
            lectures.append(Lecture(
                course=row["course"],
                description=row["description"],
                all_day=bool(row["all_day"]),
                start=datetime.fromisoformat(row["start"]),
                end=datetime.fromisoformat(row["end"])
            ))
        
        return lectures
    
def get_exercises_as_objects() -> list[Exercise]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM exercises").fetchall()
        exercises = []

        for row in rows:
            exercises.append(Exercise(
                course=row["course"],
                description=row["description"],
                all_day=bool(row["all_day"]),
                start=datetime.fromisoformat(row["start"]),
                end=datetime.fromisoformat(row["end"])
            ))

        return exercises
    
def get_projects_as_objects() -> list[Project]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM projects").fetchall()
        projects = []

        for row in rows:
            projects.append(Project(
                course=row["course"],
                description=row["description"],
                all_day=bool(row["all_day"]),
                start=datetime.fromisoformat(row["start"]),
                end=datetime.fromisoformat(row["end"])
            ))

        return projects

def get_exams_as_objects() -> list[Exam]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM exams").fetchall()
        exams = []

        for row in rows:
            exams.append(Exam(
                course=row["course"],
                description=row["description"],
                all_day=bool(row["all_day"]),
                start=datetime.fromisoformat(row["start"]),
                end=datetime.fromisoformat(row["end"])
            ))

        return exams

def update_task(
    task_id: int,
    title: str,
    description: str,
    all_day: bool,
    start: str,
    end: str,
    status: str
):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE tasks
            SET title = ?, description = ?, all_day = ?, start = ?, end = ?, status = ?
            WHERE id = ?
        """, (title, description, all_day, start, end, status, task_id)
        )

def update_lecture(
    lecture_id: int,
    course: str,
    description: str,
    all_day: bool,
    start: str,
    end: str
):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE lectures
            SET course = ?, description = ?, all_day = ?, start = ?, end = ?
            WHERE id = ?
        """, (course, description, all_day, start, end, lecture_id)
        )

def update_exercise(
    exercise_id: int,
    course: str,
    description: str,
    all_day: bool,
    start: str,
    end: str
):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE exercises
            SET course = ?, description = ?, all_day = ?, start = ?, end = ?
            WHERE id = ?
        """, (course, description, all_day, start, end, exercise_id)
        )

def update_project(
    project_id: int,
    course: str,
    description: str,
    all_day: bool,
    start: str,
    end: str
):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE projects
            SET course = ?, description = ?, all_day = ?, start = ?, end = ?
            WHERE id = ?
        """, (course, description, all_day, start, end, project_id)
        )

def update_exam(
    exam_id: int,
    course: str,
    description: str,
    all_day: bool,
    start: str,
    end: str
):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE exams
            SET course = ?, description = ?, all_day = ?, start = ?, end = ?
            WHERE id = ?
        """, (course, description, all_day, start, end, exam_id)
        )

def update_todo(todo_id: int, subject: str, title: str, notes: str):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE todos
            SET subject = ?, title = ?, notes = ?
            WHERE id = ?
        """, (subject, title, notes, todo_id)
        )

# set_todo_done and the delete_* functions return True if a row with the given
# id existed (and was updated/deleted), and False if there was no such row.

def set_todo_done(todo_id: int, done: bool) -> bool:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE todos
            SET done = ?
            WHERE id = ?
        """, (int(done), todo_id)
        )
        # SQLite counts every row the WHERE matched, even one whose done value
        # was already this, so this is 0 only when the id doesn't exist.
        return cur.rowcount > 0

def _delete_by_id(table: str, row_id: int) -> bool:
    _check_table(table)
    with get_connection() as conn:
        cur = conn.execute(f"DELETE FROM {table} WHERE id = ?", (row_id,))
        return cur.rowcount > 0

def delete_task(task_id: int) -> bool:
    return _delete_by_id("tasks", task_id)

def delete_lecture(lecture_id: int) -> bool:
    return _delete_by_id("lectures", lecture_id)

def delete_exercise(exercise_id: int) -> bool:
    return _delete_by_id("exercises", exercise_id)

def delete_project(project_id: int) -> bool:
    return _delete_by_id("projects", project_id)

def delete_exam(exam_id: int) -> bool:
    return _delete_by_id("exams", exam_id)

def delete_todo(todo_id: int) -> bool:
    return _delete_by_id("todos", todo_id)
