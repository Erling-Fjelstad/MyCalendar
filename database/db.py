import sqlite3
from datetime import date, datetime, timedelta

from models.task import Task
from models.lecture import Lecture
from models.exercise import Exercise
from models.project import Project
from models.exam import Exam
from models.todo import Todo


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect("mycalendar.db")
    conn.row_factory = sqlite3.Row
    return conn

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

def insert_task(t: Task):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO tasks (title, description, all_day, start, end, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            t.title,
            t.description,
            t.all_day,
            t.start.isoformat() if isinstance(t.start, datetime) else t.start,
            t.end.isoformat() if isinstance(t.end, datetime) else t.end,
            t.status
        ))

def insert_lecture(l: Lecture):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO lectures (course, description, all_day, start, end)
            VALUES (?, ?, ?, ?, ?)
        """, (
            l.course,
            l.description,
            l.all_day,
            l.start.isoformat() if isinstance(l.start, datetime) else l.start,
            l.end.isoformat() if isinstance(l.end, datetime) else l.end
        ))

def insert_exercise(e: Exercise):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO exercises (course, description, all_day, start, end)
            VALUES (?, ?, ?, ?, ?)
        """, (
            e.course,
            e.description,
            e.all_day,
            e.start.isoformat() if isinstance(e.start, datetime) else e.start,
            e.end.isoformat() if isinstance(e.end, datetime) else e.end
        ))

def insert_project(p: Project):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO projects (course, description, all_day, start, end)
            VALUES (?, ?, ?, ?, ?)
        """, (
            p.course,
            p.description,
            p.all_day,
            p.start.isoformat() if isinstance(p.start, datetime) else p.start,
            p.end.isoformat() if isinstance(p.end, datetime) else p.end
        ))

def insert_exam(e: Exam):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR IGNORE INTO exams (course, description, all_day, start, end)
            VALUES (?, ?, ?, ?, ?)
        """, (
            e.course,
            e.description,
            e.all_day,
            e.start.isoformat() if isinstance(e.start, datetime) else e.start,
            e.end.isoformat() if isinstance(e.end, datetime) else e.end
        ))

def insert_todo(t: Todo):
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

def get_tasks() -> list[dict]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM tasks").fetchall()
        return [dict(r) for r in rows]
    
def get_lectures() -> list[dict]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM lectures").fetchall()
        return [dict(r) for r in rows]    

def get_exercises() -> list[dict]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM exercises").fetchall()
        return [dict(r) for r in rows]

def get_projects() -> list[dict]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM projects").fetchall()
        return [dict(r) for r in rows]

def get_exams() -> list[dict]:
    with get_connection() as conn:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM exams").fetchall()
        return [dict(r) for r in rows]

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

def set_todo_done(todo_id: int, done: bool):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            UPDATE todos
            SET done = ?
            WHERE id = ?
        """, (int(done), todo_id)
        )

def delete_task(task_id: int):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM tasks WHERE id = ?", 
            (task_id,)
        )

def delete_lecture(lecture_id: int):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM lectures WHERE id = ?",
            (lecture_id,)  
        )

def delete_exercise(exercise_id: int):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM exercises WHERE id = ?",
            (exercise_id,)  
        )

def delete_project(project_id: int):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM projects WHERE id = ?",
            (project_id,)
        )

def delete_exam(exam_id: int):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM exams WHERE id = ?",
            (exam_id,)
        )

def delete_todo(todo_id: int):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM todos WHERE id = ?",
            (todo_id,)
        )