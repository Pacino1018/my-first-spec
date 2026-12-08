"""Tests for todo task models and state transitions."""

import unittest

from todo.models import Task, TaskHistory, utc_timestamp


class TestTaskModels(unittest.TestCase):
    """Test task models and state transitions."""

    def test_task_starts_open_with_required_fields(self) -> None:
        task = Task.create(task_id=1, description="Write notes")

        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "Write notes")
        self.assertEqual(task.status, "open")
        self.assertIsNone(task.completed_at)
        self.assertTrue(task.created_at)

    def test_task_description_is_trimmed(self) -> None:
        task = Task.create(task_id=1, description="  Write notes  ")

        self.assertEqual(task.description, "Write notes")

    def test_empty_task_description_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Task.create(task_id=1, description="   ")

    def test_task_history_starts_with_next_id_one(self) -> None:
        history = TaskHistory()

        self.assertEqual(history.version, 1)
        self.assertEqual(history.next_id, 1)
        self.assertEqual(history.tasks, [])

    def test_valid_description_creates_open_task(self) -> None:
        history = TaskHistory()

        task = history.add("Ship the todo CLI")

        self.assertEqual(task.status, "open")
        self.assertEqual(task.description, "Ship the todo CLI")
        self.assertEqual(history.next_id, 2)

    def test_whitespace_only_description_is_rejected_by_history(self) -> None:
        history = TaskHistory()

        with self.assertRaises(ValueError):
            history.add("   \t  ")

        self.assertEqual(history.tasks, [])
        self.assertEqual(history.next_id, 1)

    def test_duplicate_descriptions_keep_distinct_ids_in_history(self) -> None:
        history = TaskHistory()

        first = history.add("Review code")
        second = history.add("Review code")

        self.assertNotEqual(first.id, second.id)
        self.assertEqual(len(history.tasks), 2)

    def test_open_tasks_filters_completed_tasks(self) -> None:
        history = TaskHistory()
        open_task = history.add("Finish report")
        completed_task = history.add("Send update")

        completed_history_task = Task(
            id=completed_task.id,
            description=completed_task.description,
            status="completed",
            created_at=completed_task.created_at,
            completed_at=utc_timestamp(),
        )
        history.tasks = [open_task, completed_history_task]

        self.assertEqual(history.open_tasks(), [open_task])

    def test_open_tasks_is_empty_for_empty_history(self) -> None:
        history = TaskHistory()

        self.assertEqual(history.open_tasks(), [])

    def test_complete_changes_open_task_to_completed(self) -> None:
        history = TaskHistory()
        task = history.add("Finish report")

        completed = history.complete(task.id)

        self.assertEqual(completed.status, "completed")
        self.assertIsNotNone(completed.completed_at)
        self.assertEqual(history.open_tasks(), [])

    def test_complete_unknown_or_already_completed_task_is_rejected(self) -> None:
        history = TaskHistory()
        task = history.add("Send update")

        history.complete(task.id)

        with self.assertRaises(ValueError):
            history.complete(task.id)
        with self.assertRaises(ValueError):
            history.complete(999)

    def test_completed_tasks_filters_open_tasks(self) -> None:
        history = TaskHistory()
        open_task = history.add("Finish report")
        completed_task = history.complete(history.add("Send update").id)

        self.assertEqual(history.completed_tasks(), [completed_task])
        self.assertIn(open_task, history.open_tasks())

    def test_completion_timestamp_is_set_once(self) -> None:
        history = TaskHistory()
        task = history.add("Prepare release")

        completed = history.complete(task.id)

        self.assertIsNotNone(completed.completed_at)
        reloaded = TaskHistory.from_dict(history.to_dict())
        reloaded_task = reloaded.completed_tasks()[0]
        self.assertEqual(reloaded_task.completed_at, completed.completed_at)

    def test_priority_defaults_to_medium_and_is_normalized(self) -> None:
        default_task = Task.create(task_id=1, description="Default task")
        normalized_task = Task.create(task_id=2, description="High task", priority="HIGH")

        self.assertEqual(default_task.priority, "medium")
        self.assertEqual(normalized_task.priority, "high")

    def test_invalid_priority_is_rejected_without_consuming_id(self) -> None:
        history = TaskHistory()

        with self.assertRaises(ValueError):
            history.add("Urgent task", priority="urgent")

        self.assertEqual(history.next_id, 1)
        self.assertEqual(history.tasks, [])

    def test_priority_does_not_change_monotonic_ids(self) -> None:
        history = TaskHistory()

        high_task = history.add("High task", priority="high")
        default_task = history.add("Default task")

        self.assertEqual(high_task.id, 1)
        self.assertEqual(default_task.id, 2)
        self.assertEqual(history.next_id, 3)

    def test_missing_priority_in_legacy_record_loads_as_medium(self) -> None:
        task = Task.from_dict({
            "id": 1,
            "description": "Legacy task",
            "status": "open",
            "created_at": utc_timestamp(),
            "completed_at": None,
        })

        self.assertEqual(task.priority, "medium")

    def test_malformed_stored_priority_rejects_whole_history(self) -> None:
        malformed_record = {
            "id": 1,
            "description": "Malformed task",
            "status": "open",
            "priority": "urgent",
            "created_at": utc_timestamp(),
            "completed_at": None,
        }

        with self.assertRaises(ValueError):
            TaskHistory.from_dict({
                "version": 1,
                "next_id": 2,
                "tasks": [malformed_record],
            })

    def test_open_tasks_sorted_by_priority_is_stable(self) -> None:
        history = TaskHistory()
        history.add("Low one", priority="low")
        history.add("High one", priority="high")
        history.add("Medium one", priority="medium")
        history.add("High two", priority="high")

        sorted_tasks = history.sorted_open_tasks()

        self.assertEqual(
            [task.description for task in sorted_tasks],
            ["High one", "High two", "Medium one", "Low one"],
        )

    def test_sorted_open_tasks_excludes_completed_tasks(self) -> None:
        history = TaskHistory()
        open_task = history.add("Open high", priority="high")
        completed_task = history.complete(history.add("Completed low", priority="low").id)

        sorted_tasks = history.sorted_open_tasks()

        self.assertEqual(sorted_tasks, [open_task])
        self.assertNotIn(completed_task, sorted_tasks)

    def test_open_tasks_filtered_by_priority(self) -> None:
        history = TaskHistory()
        history.add("High one", priority="high")
        history.add("Low one", priority="low")
        history.add("High two", priority="high")

        filtered = history.filtered_open_tasks("high")

        self.assertEqual(
            [task.description for task in filtered],
            ["High one", "High two"],
        )

    def test_filtered_open_tasks_excludes_completed_tasks(self) -> None:
        history = TaskHistory()
        history.complete(history.add("Completed high", priority="high").id)
        open_task = history.add("Open high", priority="high")

        filtered = history.filtered_open_tasks("high")

        self.assertEqual(filtered, [open_task])

    def test_completion_preserves_priority(self) -> None:
        history = TaskHistory()
        task = history.add("High completed task", priority="high")

        completed = history.complete(task.id)

        self.assertEqual(completed.priority, "high")
        self.assertEqual(history.completed_tasks()[0].priority, "high")

    def test_completed_priority_survives_history_round_trip(self) -> None:
        history = TaskHistory()
        task = history.add("Low completed task", priority="low")
        history.complete(task.id)

        reloaded = TaskHistory.from_dict(history.to_dict())

        self.assertEqual(reloaded.completed_tasks()[0].priority, "low")

    def test_duplicate_descriptions_create_separate_tasks(self) -> None:
        """FR-012: 相同描述应创建两个独立任务，不合并、不覆盖。"""
        history = TaskHistory()

        first = history.add("买牛奶")
        second = history.add("买牛奶")

        # 两个任务的 ID 必须不同
        self.assertNotEqual(first.id, second.id)
        # 描述完全一致
        self.assertEqual(first.description, second.description)
        # 两条都作为独立任务存在于未完成列表中
        open_tasks = history.open_tasks()
        self.assertEqual(len(open_tasks), 2)
        self.assertIn(first, open_tasks)
        self.assertIn(second, open_tasks)
    def test_error_messages_are_human_readable(self) -> None:
        """FR-010: 错误信息应包含关键上下文，便于用户理解。"""
        history = TaskHistory()

        # 空描述：错误信息应说明描述不能为空
        with self.assertRaises(ValueError) as ctx:
            history.add("   ")
        self.assertIn("description", str(ctx.exception).lower())

        # 非法优先级：错误信息应列出合法取值
        with self.assertRaises(ValueError) as ctx:
            history.add("写周报", priority="urgent")
        message = str(ctx.exception).lower()
        self.assertIn("priority", message)
        for valid in ("high", "medium", "low"):
            self.assertIn(valid, message)

        # 完成不存在的任务：错误信息应包含出错的 ID
        with self.assertRaises(ValueError) as ctx:
            history.complete(999)
        self.assertIn("999", str(ctx.exception))        
if __name__ == "__main__":
    unittest.main()
