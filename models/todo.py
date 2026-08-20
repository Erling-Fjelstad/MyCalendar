from typing import Any


class Todo:
    def __init__(
        self,
        subject: str,
        title: str,
        notes: str,
        week_start: str,
        done: bool = False
    ):
        self.subject = subject
        self.title = title
        self.notes = notes
        self.week_start = week_start
        self.done = done

    def __repr__(self) -> str:
        return f"Todo(subject={self.subject!r}, title={self.title!r}, week_start={self.week_start!r}, done={self.done!r})"

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Todo):
            return NotImplemented
        return (
            self.subject == other.subject
            and self.title == other.title
            and self.week_start == other.week_start
        )
