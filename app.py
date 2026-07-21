#!/usr/bin/env python3
"""Simple command-line to-do list application."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "tasks.json"
VALID_PRIORITIES = ("High", "Medium", "Low")


def normalize_priority(priority: str) -> str:
    normalized = priority.strip().lower().capitalize()
    if normalized in VALID_PRIORITIES:
        return normalized
    return "Medium"


def load_tasks() -> List[Dict[str, object]]:
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (json.JSONDecodeError, OSError):
        return []

    if not isinstance(data, list):
        return []

    tasks: List[Dict[str, object]] = []
    for item in data:
        if isinstance(item, dict):
            title = item.get("title")
            completed = item.get("completed", False)
            task_id = item.get("id")
            priority = item.get("priority", "Medium")
            if isinstance(title, str) and isinstance(completed, bool) and isinstance(task_id, int):
                tasks.append(
                    {
                        "id": task_id,
                        "title": title,
                        "completed": completed,
                        "priority": normalize_priority(str(priority)),
                    }
                )
    return tasks


def save_tasks(tasks: List[Dict[str, object]]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as handle:
        json.dump(tasks, handle, indent=2)
        handle.write("\n")


def next_task_id(tasks: List[Dict[str, object]]) -> int:
    if not tasks:
        return 1
    return max(int(task["id"]) for task in tasks if isinstance(task.get("id"), int)) + 1


def add_task(title: str, priority: str = "Medium") -> None:
    tasks = load_tasks()
    task_id = next_task_id(tasks)
    normalized_priority = normalize_priority(priority)
    tasks.append({"id": task_id, "title": title, "completed": False, "priority": normalized_priority})
    save_tasks(tasks)
    print(f"Added task #{task_id}: {title} [{normalized_priority}]")


def view_tasks() -> None:
    tasks = load_tasks()
    if not tasks:
        print("No tasks yet.")
        return

    print("Your tasks:")
    for task in tasks:
        status = "✓" if task["completed"] else "-"
        priority = task.get("priority", "Medium")
        print(f"{task['id']}. [{status}] {task['title']} [{priority}]")


def complete_task(task_id: int) -> None:
    tasks = load_tasks()
    for task in tasks:
        if int(task["id"]) == task_id:
            task["completed"] = True
            save_tasks(tasks)
            print(f"Marked task #{task_id} as completed.")
            return

    print(f"Task #{task_id} not found.")


def delete_task(task_id: int) -> None:
    tasks = load_tasks()
    updated_tasks = [task for task in tasks if int(task["id"]) != task_id]
    if len(updated_tasks) == len(tasks):
        print(f"Task #{task_id} not found.")
        return

    save_tasks(updated_tasks)
    print(f"Deleted task #{task_id}.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage your tasks from the command line.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", nargs="+", help="Task title")
    add_parser.add_argument(
        "--priority",
        choices=VALID_PRIORITIES,
        default="Medium",
        help="Set the task priority (High, Medium, Low)",
    )

    subparsers.add_parser("view", help="View all tasks")

    complete_parser = subparsers.add_parser("complete", help="Mark a task as completed")
    complete_parser.add_argument("task_id", type=int, help="ID of the task to complete")

    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("task_id", type=int, help="ID of the task to delete")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        add_task(" ".join(args.title), args.priority)
    elif args.command == "view":
        view_tasks()
    elif args.command == "complete":
        complete_task(args.task_id)
    elif args.command == "delete":
        delete_task(args.task_id)


if __name__ == "__main__":
    main()
