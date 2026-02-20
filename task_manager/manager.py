"""TaskManager orchestrates in-memory management and persistence."""
from typing import Dict, List, Optional
from datetime import datetime
from .models import Task
from .db import MongoDBClient
from .utils import merge_sort, filter_tasks


class TaskManager:
    def __init__(self, db_client: MongoDBClient):
        # Keep in-memory cache: fast lookups without hitting DB on every operation
        self.db = db_client
        self.tasks: Dict[str, Task] = {}
        self.load_from_db()  # Populate cache from DB on startup

    def load_from_db(self) -> None:
        rows = self.db.find_all()
        self.tasks = {r["_id"]: Task.from_dict(r) for r in rows}

    def add_task(self, task: Task) -> None:
        self.tasks[task.id] = task
        self.db.insert_task(task.to_dict())

    def update_task(self, task_id: str, **changes) -> None:
        if task_id not in self.tasks:
            raise KeyError("Task ID not found")
        task = self.tasks[task_id]
        # Only allow updates to these fields (ignore anything else passed in)
        allowed = {"title", "description", "due_date", "priority", "status"}
        update_doc = {}
        for k, v in changes.items():
            if k in allowed:
                # Update in-memory object (property setter validates the value)
                setattr(task, k, v)
                # Convert datetime to ISO string for DB storage
                update_doc[k if k != "due_date" else "due_date"] = (
                    v.isoformat() if hasattr(v, "isoformat") else v
                )

        if update_doc:
            # persist only the changed fields
            modified = self.db.update_task(task_id, update_doc)
            if not modified:
                # If DB didn't modify (maybe task missing), reload to keep in-memory consistent
                self.load_from_db()

    def complete_task(self, task_id: str) -> None:
        self.update_task(task_id, status="completed")

    def delete_task(self, task_id: str) -> None:
        if task_id in self.tasks:
            del self.tasks[task_id]
        self.db.delete_task(task_id)

    def list_tasks(
        self,
        sort_by: Optional[str] = None,
        reverse: bool = False,
        **filters,
    ) -> List[Task]:
        items = list(self.tasks.values())
        items = filter_tasks(items, **filters)

        if sort_by:
            key = None
            if sort_by == "due_date":
                key = lambda t: t.due_date or datetime.max
            elif sort_by == "priority":
                priority_order = {"low": 0, "medium": 1, "high": 2}
                key = lambda t: priority_order.get(t.priority, 1)
            elif sort_by == "created_at":
                key = lambda t: t.created_at
            else:
                key = lambda t: getattr(t, sort_by, None)

            items = merge_sort(items, key=key)
            if reverse:
                items = list(reversed(items))

        return items
