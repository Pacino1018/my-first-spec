"""Task data models and state transitions."""

import datetime
from dataclasses import dataclass, field, replace


TaskStatus = str


def utc_timestamp() -> str:
    """Return a UTC timestamp in ISO 8601 format."""
    return datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")


VALID_PRIORITIES = ("high", "medium", "low")
_PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


def normalize_priority(priority: str) -> str:
    """Lowercase and validate a priority value."""
    normalized = priority.lower()
    if normalized not in VALID_PRIORITIES:
        raise ValueError("priority must be one of high, medium, low")
    return normalized


@dataclass(frozen=True)
class Task:
    """A persisted user task."""

    id: int
    description: str
    status: TaskStatus
    created_at: str
    completed_at: str | None
    priority: str = "medium"

    @classmethod
    def create(cls, task_id: int, description: str, priority: str = "medium") -> "Task":
        """Create a new open task from validated inputs."""
        if task_id <= 0:
            raise ValueError("task ID must be a positive integer")

        trimmed_description = description.strip()
        if not trimmed_description:
            raise ValueError("task description cannot be empty")

        return cls(
            id=task_id,
            description=trimmed_description,
            status="open",
            priority=normalize_priority(priority),
            created_at=utc_timestamp(),
            completed_at=None,
        )

    def to_dict(self) -> dict[str, object]:
        """Convert this task to its JSON-compatible representation."""
        return {
            "id": self.id,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Task":
        """Create a task from validated JSON-compatible data."""
        task_id = data.get("id")
        description = data.get("description")
        status = data.get("status")
        priority = data.get("priority", "medium")
        created_at = data.get("created_at")
        completed_at = data.get("completed_at")

        if not isinstance(task_id, int) or isinstance(task_id, bool) or task_id <= 0:
            raise ValueError("invalid task id")
        if not isinstance(description, str) or not description.strip():
            raise ValueError("invalid task description")
        if status not in {"open", "completed"}:
            raise ValueError("invalid task status")
        if not isinstance(priority, str):
            raise ValueError("invalid task priority")
        if not isinstance(created_at, str):
            raise TypeError("invalid task created_at")
        if completed_at is not None and not isinstance(completed_at, str):
            raise TypeError("invalid task completed_at")

        return cls(
            id=task_id,
            description=description.strip(),
            status=status,
            priority=normalize_priority(priority),
            created_at=created_at,
            completed_at=completed_at,
        )

    def complete(self) -> "Task":
        """Return this task in completed state with a completion timestamp."""
        if self.status == "completed":
            raise ValueError(f"unfinished task {self.id} was not found")

        return replace(
            self,
            status="completed",
            completed_at=utc_timestamp(),
        )


@dataclass
class TaskHistory:
    """The persisted collection of open and completed tasks."""

    version: int = 1
    next_id: int = 1
    tasks: list[Task] = field(default_factory=list)

    def add(self, description: str, priority: str = "medium") -> Task:
        """Add a new open task and advance the never-reused ID counter.

        If the task fails validation (e.g. invalid priority), the ID counter
        is NOT advanced, so a failed add does not consume an ID.
        """
        # create 先执行：非法 priority 会在这里抛 ValueError，
        # 此时 next_id 还没自增，从而满足「非法值不消耗 ID」。
        task = Task.create(self.next_id, description, priority)
        self.tasks.append(task)
        self.next_id += 1
        return task

    def complete(self, task_id: int) -> Task:
        """Mark the task with the given id as completed and return it."""
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                completed_task = task.complete()
                self.tasks[i] = completed_task
                return completed_task

        raise ValueError(f"unfinished task {task_id} was not found")

    def to_dict(self) -> dict[str, object]:
        """Convert this history to its JSON-compatible representation."""
        return {
            "version": self.version,
            "next_id": self.next_id,
            "tasks": [task.to_dict() for task in self.tasks],
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "TaskHistory":
        """Create a history from validated JSON-compatible data."""
        version = data.get("version")
        next_id = data.get("next_id")
        tasks = data.get("tasks")

        if version != 1:
            raise ValueError("unsupported task history version")
        if not isinstance(next_id, int) or isinstance(next_id, bool) or next_id <= 0:
            raise ValueError("invalid next_id")
        if not isinstance(tasks, list):
            raise TypeError("invalid tasks collection")

        parsed_tasks = [Task.from_dict(task) for task in tasks if isinstance(task, dict)]
        if len(parsed_tasks) != len(tasks):
            raise ValueError("invalid task record")

        ids = [task.id for task in parsed_tasks]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate task id")
        if any(task_id >= next_id for task_id in ids):
            raise ValueError("task id conflicts with next_id")

        return cls(version=version, next_id=next_id, tasks=parsed_tasks)

    def open_tasks(self) -> list[Task]:
        """Return tasks whose status is open."""
        return [task for task in self.tasks if task.status == "open"]

    def completed_tasks(self) -> list[Task]:
        """Return tasks whose status is completed."""
        return [task for task in self.tasks if task.status == "completed"]

    def filtered_open_tasks(self, priority: str) -> list[Task]:
        """Return open tasks matching the given (already-normalized) priority."""
        normalized = normalize_priority(priority)
        return [
            task for task in self.open_tasks() if task.priority == normalized
        ]

    def sorted_open_tasks(self) -> list[Task]:
        """Return open tasks sorted by priority (high > medium > low), stable.

        Python's sort is stable, so tasks with the same priority keep their
        original insertion (id) order.
        """
        return sorted(self.open_tasks(), key=lambda task: _PRIORITY_ORDER[task.priority])