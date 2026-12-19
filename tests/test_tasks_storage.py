from dataclasses import asdict
import pytest
from models import TaskItem
from src.models.enums import TaskPriority
from asyncpg import NotNullViolationError


class TestTaskStorage:
    @pytest.mark.parametrize(
        "user_id, title, deadline, priority",
        [   ("123", "Make a dinner", None, TaskPriority.MEDIUM),
            ("123", "Pass Homework", "2027-01-01", "high"),
            ("321", "Pass Exams", None, TaskPriority.MEDIUM),
            ("123", "    Play the guitar   ", None, TaskPriority.HIGH),
            ("321", "Make a dinner", None, "low")])
    async def test_add_task(self, db_task_connection, user_id: str, title: str, deadline: str | None, priority: TaskPriority):
        t = await db_task_connection.add_task(user_id, title, deadline, priority)
        assert t is not None
        assert t.user_id == user_id
        assert t.title == title
        assert t.deadline == deadline
        assert t.priority == priority


    @pytest.mark.parametrize(
        "user_id, title, deadline, priority, error",
        [   ("123", None, None, TaskPriority.MEDIUM, NotNullViolationError),
            (None, "Pass Homework", "2027-01-01", TaskPriority.HIGH, NotNullViolationError),
            ("123", "", None, TaskPriority.MEDIUM, ValueError),
            ("", "Pass Homework", "2027-01-01", TaskPriority.HIGH, ValueError)])

    async def test_add_task_negative(self, db_task_connection, user_id: str, title: str, deadline: str | None, priority: TaskPriority, error):
        with pytest.raises(error):
            await db_task_connection.add_task(user_id, title, deadline, priority)


    @pytest.mark.parametrize(
        "user_id",
        ["1", "2", "5"])
    async def test_get_tasks(self, db_task_connection, sample_tasks: list[TaskItem], user_id: str):
        for task in sample_tasks:
            await db_task_connection.add_task(task.user_id, task.title, task.deadline, task.priority)

        tasks = await db_task_connection.get_tasks(user_id)
        expected = [t for t in sample_tasks if t.user_id == user_id]
        assert len(tasks) == len(expected)
        assert all(t.user_id == user_id for t in tasks)


    @pytest.mark.parametrize(
        "task_id, should_exist",
        [(1, True),
        (2, True),
         (7, False)])

    async def test_get_task_by_id(self, db_task_connection, sample_tasks: list[TaskItem], task_id: int, should_exist: bool):
        for task in sample_tasks:
            await db_task_connection.add_task(task.user_id, task.title, task.deadline, task.priority)
        task = await db_task_connection.get_task_by_id(task_id)

        if should_exist:
            assert task is not None
            assert task.id == task_id
        else:
            assert task is None