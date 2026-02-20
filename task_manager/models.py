from datetime import datetime
from uuid import uuid4
from typing import Optional


class Task:
    """Represents a Task with encapsulated attributes.

    Attributes are accessed via properties to enforce validation.
    This prevents invalid states (e.g., priority='invalid') from being set.
    """

    VALID_PRIORITIES = {"low", "medium", "high"}
    VALID_STATUSES = {"pending", "in_progress", "completed"}

    def __init__(
        self,
        title: str,
        description: str = "",
        due_date: Optional[datetime] = None,
        priority: str = "medium",
        status: str = "pending",
        task_id: Optional[str] = None,
        created_at: Optional[datetime] = None,
    ) -> None:
        self._id = task_id or str(uuid4())
        self.title = title
        self.description = description
        self.due_date = due_date
        self.priority = priority
        self.status = status
        self._created_at = created_at or datetime.now()

    @property
    def id(self) -> str:
        return self._id

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, val: str) -> None:
        # Validate: title cannot be empty or non-string
        if not val or not isinstance(val, str):
            raise ValueError("Title must be a non-empty string")
        self._title = val.strip()

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, val: str) -> None:
        self._description = val.strip() if isinstance(val, str) else ""

    @property
    def due_date(self) -> Optional[datetime]:
        return self._due_date

    @due_date.setter
    def due_date(self, val: Optional[datetime]) -> None:
        if val is not None and not isinstance(val, datetime):
            raise ValueError("due_date must be a datetime or None")
        self._due_date = val

    @property
    def priority(self) -> str:
        return self._priority

    @priority.setter
    def priority(self, val: str) -> None:
        # Restrict to allowed priority levels to avoid invalid DB entries
        if not isinstance(val, str) or val.lower() not in self.VALID_PRIORITIES:
            raise ValueError(f"priority must be one of {self.VALID_PRIORITIES}")
        self._priority = val.lower()

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, val: str) -> None:
        if not isinstance(val, str) or val.lower() not in self.VALID_STATUSES:
            raise ValueError(f"status must be one of {self.VALID_STATUSES}")
        self._status = val.lower()

    def to_dict(self) -> dict:
        return {
            "_id": self._id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Task":
        due = None
        if d.get("due_date"):
            due = datetime.fromisoformat(d["due_date"])
        created = datetime.fromisoformat(d["created_at"]) if d.get("created_at") else None
        return cls(
            title=d.get("title", ""),
            description=d.get("description", ""),
            due_date=due,
            priority=d.get("priority", "medium"),
            status=d.get("status", "pending"),
            task_id=d.get("_id"),
            created_at=created,
        )

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title={self.title}, status={self.status})"

    def __str__(self) -> str:
        due = self.due_date.isoformat() if self.due_date else "-"
        return f"{self.id} | {self.title} | {self.priority} | {self.status} | due: {due}"
