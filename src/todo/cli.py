"""Command-line interface for the todo application."""

import argparse
import sys
from collections.abc import Sequence

from .models import normalize_priority
from .storage import get_data_file_path, load_history, save_history


class TodoArgumentParser(argparse.ArgumentParser):
    """Argument parser that reports concise usage errors."""

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(2, f"Error: {message}\n")


def build_parser() -> TodoArgumentParser:
    """Build the shared todo command parser."""
    parser = TodoArgumentParser(prog="todo")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="add a task")
    add_parser.add_argument("description", nargs="+", help="task description")
    add_parser.add_argument(
        "-p", "--priority", default="medium", help="task priority"
    )

    list_parser = subparsers.add_parser("list", help="list unfinished tasks")
    list_parser.add_argument(
        "--sort-priority", action="store_true", help="sort unfinished tasks by priority"
    )
    list_parser.add_argument(
        "-p", "--priority", help="filter unfinished tasks by priority"
    )

    done_parser = subparsers.add_parser("done", help="mark a task complete")
    done_parser.add_argument("task_id", help="task identifier")

    subparsers.add_parser("completed", help="review completed tasks")
    return parser


def print_error(message: str) -> None:
    """Write a concise user-facing error to standard error."""
    print(f"Error: {message}", file=sys.stderr)


def add_task(description_parts: Sequence[str], priority: str = "medium") -> int:
    """Add and persist one task description with a validated priority."""
    description = " ".join(description_parts).strip()
    if not description:
        print_error("task description cannot be empty")
        return 2

    path = get_data_file_path()

    try:
        history = load_history(path)
        task = history.add(description, priority=priority)
        save_history(path, history)
    except (OSError, ValueError, TypeError) as error:
        print_error(str(error))
        return 1

    print(f"Added task {task.id}: {task.description} [{task.priority}]")
    return 0


def list_tasks(sort_priority: bool = False, priority: str | None = None) -> int:
    """Load and print unfinished tasks, optionally filtered and sorted by priority."""
    normalized_priority: str | None = None
    if priority is not None:
        try:
            normalized_priority = normalize_priority(priority)
        except ValueError as error:
            print_error(str(error))
            return 1

    path = get_data_file_path()

    try:
        history = load_history(path)
    except (OSError, ValueError, TypeError) as error:
        print_error(str(error))
        return 1

    if normalized_priority is not None:
        open_tasks = history.filtered_open_tasks(normalized_priority)
    elif sort_priority:
        open_tasks = history.sorted_open_tasks()
    else:
        open_tasks = history.open_tasks()

    if normalized_priority is not None and sort_priority:
        open_tasks = sorted(
            open_tasks,
            key=lambda task: ({"high": 0, "medium": 1, "low": 2}[task.priority], task.id),
        )

    if not open_tasks:
        if normalized_priority is not None:
            print(f"No unfinished tasks with priority {normalized_priority}.")
        else:
            print("No unfinished tasks.")
        return 0

    for task in open_tasks:
        if sort_priority or normalized_priority is not None:
            print(f"{task.id}  {task.priority}  {task.description}")
        else:
            print(f"{task.id}  {task.description}")
    return 0


def done_task(task_id_text: str) -> int:
    """Complete a persisted open task by positive integer ID."""
    try:
        task_id = int(task_id_text)
    except (TypeError, ValueError):·
        print_error("task ID must be a positive integer")
        return 2

    if task_id <= 0:
        print_error("task ID must be a positive integer")
        return 2

    path = get_data_file_path()
    try:
        history = load_history(path)
        task = history.complete(task_id)
        save_history(path, history)
    except (OSError, ValueError, TypeError) as error:
        print_error(str(error))
        return 1

    print(f"Completed task {task.id}: {task.description}")
    return 0


def completed_tasks() -> int:
    """Load and print completed tasks with completion timestamps."""
    path = get_data_file_path()

    try:
        history = load_history(path)
    except (OSError, ValueError, TypeError) as error:
        print_error(str(error))
        return 1

    tasks = history.completed_tasks()
    if not tasks:
        print("No completed tasks.")
        return 0

    for task in tasks:
        print(f"{task.id}  {task.description}  {task.completed_at}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Parse the todo command-line arguments and dispatch the selected command."""
    parser = build_parser()
    arguments = parser.parse_args(argv)

    if arguments.command == "add":
        return add_task(arguments.description, arguments.priority)
    if arguments.command == "list":
        return list_tasks(arguments.sort_priority, arguments.priority)
    if arguments.command == "done":
        return done_task(arguments.task_id)
    if arguments.command == "completed":
        return completed_tasks()

    return 0
