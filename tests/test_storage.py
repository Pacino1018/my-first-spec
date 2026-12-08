"""Tests for local JSON todo storage."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from todo.models import TaskHistory
from todo.storage import get_data_directory, get_data_file_path, load_history, save_history


class TestTaskStorage(unittest.TestCase):
    """Test task-history persistence."""

    def test_missing_file_starts_empty_history(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            history = load_history(Path(directory) / "missing.json")

            self.assertEqual(history.version, 1)
            self.assertEqual(history.next_id, 1)
            self.assertEqual(history.tasks, [])

    def test_history_round_trips_through_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            history = TaskHistory()
            history.add("Review pull request")

            save_history(path, history)
            loaded = load_history(path)

            self.assertEqual(loaded.to_dict(), history.to_dict())

    def test_malformed_json_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_text("{not-json", encoding="utf-8")

            with self.assertRaises(ValueError):
                load_history(path)

    def test_invalid_history_shape_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_text(json.dumps({"version": 1, "next_id": 1}), encoding="utf-8")

            with self.assertRaises(ValueError):
                load_history(path)

    def test_write_failure_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent_file = Path(directory) / "not-a-directory"
            parent_file.write_text("blocked", encoding="utf-8")
            path = parent_file / "tasks.json"

            with self.assertRaises(OSError):
                save_history(path, TaskHistory())

    def test_data_paths_are_beneath_application_directory(self) -> None:
        data_directory = get_data_directory()

        self.assertEqual(get_data_file_path(), data_directory / "tasks.json")

    def test_added_valid_and_duplicate_tasks_persist_separately(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            history = TaskHistory()
            history.add("Review code")
            history.add("Review code")

            save_history(path, history)
            loaded = load_history(path)

            self.assertEqual([task.id for task in loaded.tasks], [1, 2])
            self.assertEqual(
                [task.description for task in loaded.tasks],
                ["Review code", "Review code"],
            )

    def test_whitespace_only_description_is_not_persisted(self) -> None:
        history = TaskHistory()

        with self.assertRaises(ValueError):
            history.add(" \n \t ")

        self.assertEqual(history.tasks, [])

    def test_invalid_utf8_is_rejected_as_malformed_storage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_bytes(b"\xff\xfe")

            with self.assertRaises(ValueError):
                load_history(path)

    def test_inaccessible_file_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            path.write_text("{}", encoding="utf-8")

            with patch.object(Path, "read_text", side_effect=PermissionError("blocked")):
                with self.assertRaises(PermissionError):
                    load_history(path)

    def test_inaccessible_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"

            with patch.object(Path, "write_text", side_effect=OSError("blocked")):
                with self.assertRaises(OSError):
                    save_history(path, TaskHistory())


if __name__ == "__main__":
    unittest.main()
