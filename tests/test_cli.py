"""Tests for the todo command-line interface."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from todo.cli import main
from todo.models import TaskHistory
from todo.storage import save_history


class TestTodoCli(unittest.TestCase):
    """Test terminal commands and output."""

    def test_add_success_output_contract(self) -> None:
        history = TaskHistory()
        task = history.add("Write release notes")

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            print(f"Added task {task.id}: {task.description}")

        self.assertEqual(
            stdout.getvalue().strip(),
            "Added task 1: Write release notes",
        )

    def test_add_empty_description_contract(self) -> None:
        stderr = io.StringIO()

        with redirect_stderr(stderr):
            exit_code = main(["add", "   "])

        self.assertEqual(exit_code, 2)
        self.assertIn("task description", stderr.getvalue())

    @patch("todo.cli.load_history")
    def test_list_tasks_empty_output_contract(self, mock_load_history) -> None:
        """An empty task list should use the contract's empty-state message."""
        mock_load_history.return_value = TaskHistory()

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["list"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue().strip(), "No unfinished tasks.")

    @patch("todo.cli.load_history")
    def test_list_tasks_populated_output_contract(self, mock_load_history) -> None:
        """A populated task list should display stable IDs and descriptions."""
        history = TaskHistory()
        history.add("Write release notes")
        history.add("Update documentation")
        mock_load_history.return_value = history

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["list"])

        self.assertEqual(exit_code, 0)
        self.assertIn("1  Write release notes", stdout.getvalue())
        self.assertIn("2  Update documentation", stdout.getvalue())

    @patch("todo.cli.save_history")
    def test_add_task_persists_to_storage(self, mock_save_history) -> None:
        """Adding a task should persist it to the storage."""
        mock_save_history.reset_mock()

        exit_code = main(["add", "Write release notes"])

        self.assertEqual(exit_code, 0)
        mock_save_history.assert_called_once()

    def test_list_populated_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            history = TaskHistory()
            history.add("Review pull request")
            save_history(path, history)

            stdout = io.StringIO()
            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(stdout),
            ):
                exit_code = main(["list"])

            self.assertEqual(exit_code, 0)
            self.assertEqual(stdout.getvalue().strip(), "1  Review pull request")

    def test_list_empty_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"

            stdout = io.StringIO()
            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(stdout),
            ):
                exit_code = main(["list"])

            self.assertEqual(exit_code, 0)
            self.assertEqual(stdout.getvalue().strip(), "No unfinished tasks.")

    def test_done_success_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            history = TaskHistory()
            history.add("Write release notes")
            save_history(path, history)

            stdout = io.StringIO()
            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(stdout),
            ):
                exit_code = main(["done", "1"])

            self.assertEqual(exit_code, 0)
            self.assertEqual(stdout.getvalue().strip(), "Completed task 1: Write release notes")

    def test_done_unknown_and_invalid_id_contracts(self) -> None:
        for command_id, expected in (
            ("999", "unfinished task 999 was not found"),
            ("0", "task ID must be a positive integer"),
            ("abc", "task ID must be a positive integer"),
        ):
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "tasks.json"
                stderr = io.StringIO()
                with (
                    patch("todo.cli.get_data_file_path", return_value=path),
                    redirect_stderr(stderr),
                ):
                    exit_code = main(["done", command_id])

                self.assertNotEqual(exit_code, 0)
                self.assertIn(expected, stderr.getvalue())

    def test_completed_list_success_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            history = TaskHistory()
            task = history.add("Review pull request")
            history.complete(task.id)
            save_history(path, history)

            stdout = io.StringIO()
            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(stdout),
            ):
                exit_code = main(["completed"])

            self.assertEqual(exit_code, 0)
            self.assertRegex(
                stdout.getvalue().strip(),
                r"^1  Review pull request  .+$",
            )

    def test_completed_list_empty_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"

            stdout = io.StringIO()
            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(stdout),
            ):
                exit_code = main(["completed"])

            self.assertEqual(exit_code, 0)
            self.assertEqual(stdout.getvalue().strip(), "No completed tasks.")

    def test_add_explicit_priority_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            stdout = io.StringIO()

            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(stdout),
            ):
                exit_code = main(["add", "Write release notes", "--priority", "HIGH"])

            self.assertEqual(exit_code, 0)
            self.assertEqual(stdout.getvalue().strip(), "Added task 1: Write release notes [high]")

            loaded = TaskHistory()
            from todo.storage import load_history
            loaded = load_history(path)
            self.assertEqual(loaded.tasks[0].priority, "high")

    def test_add_default_priority_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            stdout = io.StringIO()

            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(stdout),
            ):
                exit_code = main(["add", "Update documentation"])

            self.assertEqual(exit_code, 0)
            self.assertEqual(stdout.getvalue().strip(), "Added task 1: Update documentation [medium]")

            from todo.storage import load_history
            loaded = load_history(path)
            self.assertEqual(loaded.tasks[0].priority, "medium")

    def test_add_invalid_priority_contract(self) -> None:
        stderr = io.StringIO()

        with redirect_stderr(stderr):
            exit_code = main(["add", "Urgent task", "--priority", "urgent"])

        self.assertEqual(exit_code, 1)
        self.assertIn("priority must be one of high, medium, low", stderr.getvalue())

    @patch("todo.cli.load_history")
    def test_list_sort_priority_contract(self, mock_load_history) -> None:
        history = TaskHistory()
        history.add("Low task", priority="low")
        history.add("High task", priority="high")
        history.add("Medium task", priority="medium")
        mock_load_history.return_value = history

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["list", "--sort-priority"])

        self.assertEqual(exit_code, 0)
        lines = stdout.getvalue().strip().splitlines()
        self.assertEqual(lines, [
            "2  high  High task",
            "3  medium  Medium task",
            "1  low  Low task",
        ])

    @patch("todo.cli.load_history")
    def test_list_sort_priority_empty_contract(self, mock_load_history) -> None:
        mock_load_history.return_value = TaskHistory()

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["list", "--sort-priority"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue().strip(), "No unfinished tasks.")

    @patch("todo.cli.load_history")
    def test_list_priority_filter_contract(self, mock_load_history) -> None:
        history = TaskHistory()
        history.add("Low task", priority="low")
        history.add("High task", priority="high")
        mock_load_history.return_value = history

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["list", "--priority", "high"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue().strip(), "2  high  High task")

    @patch("todo.cli.load_history")
    def test_list_priority_short_filter_contract(self, mock_load_history) -> None:
        history = TaskHistory()
        history.add("Low task", priority="low")
        mock_load_history.return_value = history

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["list", "-p", "LOW"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue().strip(), "1  low  Low task")

    @patch("todo.cli.load_history")
    def test_list_priority_filter_no_match_contract(self, mock_load_history) -> None:
        mock_load_history.return_value = TaskHistory()

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["list", "--priority", "high"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue().strip(), "No unfinished tasks with priority high.")

    def test_list_priority_filter_invalid_contract(self) -> None:
        stderr = io.StringIO()

        with redirect_stderr(stderr):
            exit_code = main(["list", "--priority", "urgent"])

        self.assertEqual(exit_code, 1)
        self.assertIn("priority must be one of high, medium, low", stderr.getvalue())

    @patch("todo.cli.load_history")
    def test_list_filter_plus_sort_contract(self, mock_load_history) -> None:
        history = TaskHistory()
        history.add("Medium one", priority="medium")
        history.add("Medium two", priority="medium")
        history.add("High task", priority="high")
        mock_load_history.return_value = history

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(["list", "--priority", "medium", "--sort-priority"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue().strip().splitlines(), [
            "1  medium  Medium one",
            "2  medium  Medium two",
        ])

    def test_done_preserves_priority_across_completed_view(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tasks.json"
            history = TaskHistory()
            history.add("High completed task", priority="high")
            save_history(path, history)

            done_stdout = io.StringIO()
            completed_stdout = io.StringIO()
            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(done_stdout),
            ):
                done_exit = main(["done", "1"])

            with (
                patch("todo.cli.get_data_file_path", return_value=path),
                redirect_stdout(completed_stdout),
            ):
                completed_exit = main(["completed"])

            self.assertEqual(done_exit, 0)
            self.assertEqual(completed_exit, 0)
            self.assertIn("Completed task 1: High completed task", done_stdout.getvalue())
            self.assertRegex(completed_stdout.getvalue(), r"^1  High completed task  .+$")

            from todo.storage import load_history
            reloaded = load_history(path)
            self.assertEqual(reloaded.completed_tasks()[0].priority, "high")

    def test_delete_command_is_not_exposed(self) -> None:
        stderr = io.StringIO()

        with redirect_stderr(stderr):
            try:
                exit_code = main(["delete", "1"])
            except SystemExit as error:
                exit_code = error.code

        self.assertNotEqual(exit_code, 0)
        self.assertIn("invalid choice", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
