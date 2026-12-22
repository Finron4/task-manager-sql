import pytest
from src.models.task_model import TaskItem
from src.models.enums import TaskPriority
from asyncpg import NotNullViolationError, DataError
from src.models.tasks_exceptions import InvalidDeadlineError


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


    async def test_update_task(self, db_task_connection):
        task = await db_task_connection.add_task(user_id="1", title="title 1")
        task.deadline =  "2021-01-10"
        task.priority = TaskPriority.HIGH
        task.title = "Updated"
        task_updated = await db_task_connection.update_task(task)
        assert task_updated is not None
        assert task_updated.id == task.id
        assert task_updated.title == task.title
        assert task_updated.deadline == task.deadline
        assert task_updated.priority == task.priority


    @pytest.mark.parametrize(
        "title, deadline, priority, error",
         [(None, "", TaskPriority.HIGH, NotNullViolationError),
          ("asd", "asdasdasd", TaskPriority.MEDIUM, InvalidDeadlineError),
          ("asd", None, None, NotNullViolationError),
          ("asd", None, 23542, DataError),
          ("asd", 23542, TaskPriority.MEDIUM, DataError)])

    async def test_update_task_negative(self, db_task_connection, title: str, deadline, priority, error):
        task = await db_task_connection.add_task(user_id="1", title="title 1")
        task.title = title
        task.deadline = deadline
        task.priority = priority
        with pytest.raises(error):
            await db_task_connection.update_task(task)

    @pytest.mark.parametrize(
        "task_id, task_exist",
        [   (1, True),
            (2, True),
            (7, False)])

    async def test_delete_task(self, db_task_connection, sample_tasks: list[TaskItem], task_id: int, task_exist: bool):
        for task in sample_tasks:
            await db_task_connection.add_task(task.user_id, task.title, task.deadline, task.priority)
        task = await db_task_connection.delete_task(task_id)
        if task_exist:
            assert task is not None
            assert task.id == task_id
        else:
            assert task is None
        assert await db_task_connection.get_task_by_id(task_id) is None


    async def test_delete_all_tasks(self, db_task_connection, sample_tasks: list[TaskItem]):
        for task in sample_tasks:
            await db_task_connection.add_task(task.user_id, task.title, task.deadline, task.priority)
        user_tasks = await db_task_connection.get_tasks("1")
        len_user1 = sum(1 for _ in user_tasks)
        count = await db_task_connection.delete_all_tasks("1")
        assert count == len_user1


    async def test_delete_completed_tasks(self, db_task_connection):
        t1 = await db_task_connection.add_task("1", "title 1")
        t2 = await db_task_connection.add_task("1", "title 2")
        t3 = await db_task_connection.add_task("1", "title 3")
        t4 = await db_task_connection.add_task("1", "title 4")
        t5 = await db_task_connection.add_task("2", "title 5")

        t1.done = True
        await db_task_connection.update_task(t1)
        t4.done = True
        await db_task_connection.update_task(t4)
        t5.done = True
        await db_task_connection.update_task(t5)

        deleted_complete = await db_task_connection.delete_completed_tasks("1")
        task_not_deleted = await db_task_connection.get_tasks("1")
        assert deleted_complete == 2
        assert len(task_not_deleted) == 2
        assert await db_task_connection.get_task_by_id(t1.id) is None
        assert await db_task_connection.get_task_by_id(t4.id) is None
        assert await db_task_connection.get_task_by_id(t3.id) is not None
        assert await db_task_connection.get_task_by_id(t2.id) is not None
        assert await db_task_connection.get_task_by_id(t5.id) is not None