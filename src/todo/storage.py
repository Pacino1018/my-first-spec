"""Local JSON persistence for the todo application."""

import json
import os
from pathlib import Path

from .models import TaskHistory


APP_DIRECTORY_NAME = "todo"
DATA_FILE_NAME = "tasks.json"


def get_data_directory() -> Path:
    """Return the per-user application data directory."""
    if os.name == "nt":
        base_directory = os.environ.get("LOCALAPPDATA")
        if base_directory:
            return Path(base_directory) / APP_DIRECTORY_NAME

    base_directory = os.environ.get("XDG_DATA_HOME")
    if base_directory:
        return Path(base_directory) / APP_DIRECTORY_NAME

    return Path.home() / ".local" / "share" / APP_DIRECTORY_NAME


def get_data_file_path() -> Path:
    """Return the JSON task-history file path."""
    return get_data_directory() / DATA_FILE_NAME


def load_history(path: Path) -> TaskHistory:
    """Load and validate a task history, returning an empty history if absent."""
    if not path.exists():
        return TaskHistory()

    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except UnicodeDecodeError as error:
        raise ValueError("stored task history is not valid UTF-8") from error
    except json.JSONDecodeError as error:
        raise ValueError("stored task history contains malformed JSON") from error

    if not isinstance(data, dict):
        raise TypeError("stored task history must be a JSON object")

    try:
        return TaskHistory.from_dict(data)
    except (TypeError, KeyError) as error:
        raise ValueError("stored task history is invalid") from error


def save_history(path: Path, history: TaskHistory) -> None:
    """Write a task history to UTF-8 JSON without introducing third-party dependencies."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(f"{path.name}.tmp")

    try:
        temporary_path.write_text(
            json.dumps(history.to_dict(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(path)
    except OSError:
        if temporary_path.exists():
            temporary_path.unlink(missing_ok=True)
        raise
