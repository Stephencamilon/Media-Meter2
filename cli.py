"""Command-line interface for the Task Management application."""
import argparse
from datetime import datetime
from task_manager.db import MongoDBClient
from task_manager.manager import TaskManager
from task_manager.models import Task
from dotenv import load_dotenv
import os


def parse_date(s: str):
    try:
        return datetime.fromisoformat(s)
    except Exception:
        raise argparse.ArgumentTypeError("Date must be ISO format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS")


def cmd_add(args, manager: TaskManager):
    title = args.title or input("Title: ")
    description = args.description or input("Description (optional): ")
    due = None
    if args.due:
        due = parse_date(args.due)
    elif input("Add due date? (y/N): ").lower().startswith("y"):
        raw = input("Due date (ISO): ")
        due = parse_date(raw)

    priority = args.priority or input("Priority [low/medium/high]: ") or "medium"

    task = Task(title=title, description=description, due_date=due, priority=priority)
    manager.add_task(task)
    print(f"Added task {task.id}")


def cmd_list(args, manager: TaskManager):
    filters = {}
    if args.status:
        filters["status"] = args.status
    if args.priority:
        filters["priority"] = args.priority
    if args.due_before:
        filters["due_before"] = parse_date(args.due_before)
    if args.due_after:
        filters["due_after"] = parse_date(args.due_after)

    items = manager.list_tasks(sort_by=args.sort_by, reverse=args.reverse, **filters)
    for t in items:
        print(str(t))


def cmd_update(args, manager: TaskManager):
    if not args.id:
        raise SystemExit("--id is required for update")
    changes = {}
    if args.title:
        changes["title"] = args.title
    if args.description:
        changes["description"] = args.description
    if args.due:
        changes["due_date"] = parse_date(args.due)
    if args.priority:
        changes["priority"] = args.priority
    if args.status:
        changes["status"] = args.status

    manager.update_task(args.id, **changes)
    print("Task updated")


def cmd_complete(args, manager: TaskManager):
    if not args.id:
        raise SystemExit("--id is required to complete a task")
    manager.complete_task(args.id)
    print("Task marked completed")


def cmd_delete(args, manager: TaskManager):
    if not args.id:
        raise SystemExit("--id is required to delete a task")
    manager.delete_task(args.id)
    print("Task deleted (if existed)")


def main():
    load_dotenv()
    uri = os.getenv("MONGO_URI")
    dbname = os.getenv("MONGO_DB", "taskdb")
    db = MongoDBClient(uri, dbname)
    manager = TaskManager(db)

    # Build CLI with subcommands (add, list, update, complete, delete)
    # Each subcommand calls a handler function with the manager instance
    parser = argparse.ArgumentParser(description="Task Manager CLI")
    sub = parser.add_subparsers(dest="cmd")

    p_add = sub.add_parser("add")
    p_add.add_argument("--title", help="Task title")
    p_add.add_argument("--description", help="Task description")
    p_add.add_argument("--due", help="Due date (ISO)")
    p_add.add_argument("--priority", choices=["low", "medium", "high"])
    p_add.set_defaults(func=lambda a: cmd_add(a, manager))

    p_list = sub.add_parser("list")
    p_list.add_argument("--status", choices=["pending", "in_progress", "completed"])
    p_list.add_argument("--priority", choices=["low", "medium", "high"])
    p_list.add_argument("--due-before", dest="due_before", help="ISO date")
    p_list.add_argument("--due-after", dest="due_after", help="ISO date")
    p_list.add_argument("--sort-by", dest="sort_by", choices=["due_date", "priority", "created_at"], help="Sort key")
    p_list.add_argument("--reverse", action="store_true")
    p_list.set_defaults(func=lambda a: cmd_list(a, manager))

    p_upd = sub.add_parser("update")
    p_upd.add_argument("--id", required=True)
    p_upd.add_argument("--title")
    p_upd.add_argument("--description")
    p_upd.add_argument("--due")
    p_upd.add_argument("--priority", choices=["low", "medium", "high"])
    p_upd.add_argument("--status", choices=["pending", "in_progress", "completed"])
    p_upd.set_defaults(func=lambda a: cmd_update(a, manager))

    p_comp = sub.add_parser("complete")
    p_comp.add_argument("--id", required=True)
    p_comp.set_defaults(func=lambda a: cmd_complete(a, manager))

    p_del = sub.add_parser("delete")
    p_del.add_argument("--id", required=True)
    p_del.set_defaults(func=lambda a: cmd_delete(a, manager))

    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        return
    try:
        args.func(args)
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
