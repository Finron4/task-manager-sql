from src.user.user_stats import UserStats
from models import TaskPriority
from src.models.tasks_exceptions import PermissionDeniedError, InvalidDeadlineError, TaskNotFoundError, EmptyTitleError
from src.tasks_manager import TaskManager
import pytest
from contextlib import nullcontext as does_not_raise


class TestTaskManager:
    @pytest.mark.parametrize(
        "user_id, title, deadline, priority",
        [   ("123", "Make a dinner", None, TaskPriority.MEDIUM),
            ("123", "Pass Homework", "2027-01-01", "high"),
            ("321", "Pass Exams", None, TaskPriority.MEDIUM),
            ("123", "    Play the guitar   ", None, TaskPriority.HIGH),
            ("321", "Make a dinner", None, "low")])

    async def test_add_task_success(self, task_manager: TaskManager, user_id: str, title: str, deadline:str | None, priority):
        task = await task_manager.add_task(user_id=user_id, title=title, deadline=deadline, priority=priority)
        assert task.title == title.strip()
        assert task.deadline == deadline
        assert task.priority == priority



    @pytest.mark.parametrize(
        "user_id, title, deadline, priority, expected_error",
        [   ("123", "", None, TaskPriority.MEDIUM, EmptyTitleError),
            ("123", "    ", None, TaskPriority.MEDIUM, EmptyTitleError),
            ("23", "Valid title", "123", TaskPriority.MEDIUM, InvalidDeadlineError),
            ("23", "Valid title", "2026-22-22", TaskPriority.MEDIUM, InvalidDeadlineError),
            ("123", "Valid title", None, "nice", ValueError)])

    async def test_add_task_negative(self, task_manager: TaskManager, user_id: str, title: str, deadline: str | None, priority, expected_error):
        with pytest.raises(expected_error):
            await task_manager.add_task(user_id=user_id, title=title, deadline=deadline, priority=priority)



    @pytest.mark.parametrize(
        "user_id, status, expected_count",
        [   ("123", "all", 3),
            ("123", "done", 1),
            ("321", "all", 1),
            ("321", "overdue", 1)])

    async def test_get_user_tasks_success(self, task_manager: TaskManager, user_id: str, status: str, expected_count: int):
        await task_manager.add_task("123", "Active 1")
        await task_manager.add_task("123", "Active 2", deadline="2030-01-01")
        t3 = await task_manager.add_task("123", "Done")
        await task_manager.toggle_status("123", t3.id)
        await task_manager.add_task("321", "Overdue", deadline="2020-01-01")

        tasks = await task_manager.get_user_tasks(user_id=user_id, status=status)
        assert len(tasks) == expected_count



    @pytest.mark.parametrize(
        "user_id, status, expected_error",
        [   ("123", "nothing", ValueError),
            ("123", "", EmptyTitleError),
            ("123", None, EmptyTitleError)])

    async def test_get_user_tasks_negative(self, task_manager: TaskManager, user_id: str, status: str, expected_error):
        with pytest.raises(expected_error):
            await task_manager.get_user_tasks(user_id=user_id, status=status)



    @pytest.mark.parametrize(
        "user_id, task_id",
        [   ("1", 1),
            ("1", 2),
            ("1", 3),
        ])
    async def test_toggle_status_success(self, task_manager: TaskManager, user_id: str, task_id: int):
        t1 = await task_manager.add_task("1", "Active 1")
        t2 = await task_manager.add_task("1", "Active 2")
        t3 = await task_manager.add_task("1", "Active 3")
        await task_manager.toggle_status(user_id, t3.id)
        assert t3.done is True
        await task_manager.toggle_status(user_id, t2.id)
        assert t2.done is True
        await task_manager.toggle_status(user_id, t3.id)
        assert t3.done is False
        assert t1.done is False


    @pytest.mark.parametrize(
        "user_id, task_id, expected_error",
        [   ("2", 1, PermissionDeniedError),
            ("1", 3, TaskNotFoundError)])

    async def test_toggle_status_negative(self, task_manager: TaskManager, user_id: str, task_id, expected_error):
        await task_manager.add_task("1", "Active 1")
        with pytest.raises(expected_error):
            await task_manager.toggle_status(user_id, task_id)


    @pytest.mark.parametrize(
        "user_id, task_id, new_title, deadline, priority",
        [   ("1", 1, "Hello", None, TaskPriority.MEDIUM),
            ("1", 2, "Hello", "2027-01-01", None),
            ("1", 1, "Pass", None, TaskPriority.HIGH)])

    async def test_edit_task_success(self, task_manager: TaskManager, user_id: str, task_id, new_title, deadline, priority):
        await task_manager.add_task("1", "Active 1")
        await task_manager.add_task("1", "Active 2", deadline="2030-01-01")
        assert await task_manager.edit_task(user_id, task_id, new_title, deadline, priority)



    @pytest.mark.parametrize(
            "user_id, use_existing_task, new_title, deadline, priority, expected_error",
        [   ("1", True, "", None, TaskPriority.MEDIUM, EmptyTitleError),
            ("1", False, "", None, TaskPriority.MEDIUM, EmptyTitleError),
            ("1", True, "Test", None, "nothing", ValueError),
            ("2", True, "Test", None, TaskPriority.MEDIUM, PermissionDeniedError),
            ("2", False, "Test", None, TaskPriority.MEDIUM, TaskNotFoundError)
        ])

    async def test_edit_task_negative(self, task_manager: TaskManager, user_id: str, use_existing_task,
                                      new_title, deadline, priority, expected_error):
        t1 = await task_manager.add_task("1", "Active 1")
        target_id = t1.id if use_existing_task else 999999
        with pytest.raises(expected_error):
            await task_manager.edit_task(user_id, target_id, new_title, deadline, priority)



    @pytest.mark.parametrize(
        "user_id, task_id",
        [   ("1", 1),
            ("1", 2)])

    async def test_delete_task_success(self, task_manager: TaskManager, user_id: str, task_id:int):
        await task_manager.add_task("1", "Active 1")
        await task_manager.add_task("1", "Active 2")
        assert await task_manager.delete_task(user_id, task_id)



    @pytest.mark.parametrize(
        "user_id, use_existing_task, expected_error",
        [   ("1", False, TaskNotFoundError),
            ("2", True, PermissionDeniedError),
            ("2", False, TaskNotFoundError)])

    async def test_delete_task_negative(self, task_manager: TaskManager, user_id: str, use_existing_task: bool, expected_error):
        t1 = await task_manager.add_task("1", "Active 1")
        target_id = t1.id if use_existing_task else 999999
        with pytest.raises(expected_error):
            await task_manager.delete_task(user_id, target_id)




    @pytest.mark.parametrize(
        "user_id",
        ["1"])
    async def test_delete_all_tasks_success(self, task_manager: TaskManager, user_id: str):
        await task_manager.add_task("1", "Active 1")
        await task_manager.add_task("1", "Active 2")
        await task_manager.add_task("1", "Active 3")
        await task_manager.add_task("2", "Other user task")

        count = await task_manager.delete_all_tasks(user_id)
        assert count == 3
        assert len(await task_manager.get_user_tasks(user_id)) == 0
        assert len(await task_manager.get_user_tasks("2")) == 1




    @pytest.mark.parametrize(
        "user_id", ["1"])

    async def test_delete_all_completed_tasks_success(self, task_manager: TaskManager, user_id: str):
        t1 = await task_manager.add_task("1", "Active 1")
        t2 = await task_manager.add_task("1", "Active 2")
        await task_manager.add_task("1", "Active 3")
        await task_manager.toggle_status(t1.user_id, t1.id)
        await task_manager.toggle_status(t2.user_id, t2.id)

        count = await task_manager.delete_all_completed_tasks(user_id)
        assert len(await task_manager.get_user_tasks(user_id)) == 1
        assert count == 2


    @pytest.mark.parametrize(
        "user_id, title",
        [   ("1", "Active"),
            ("1", "Pass")])

    async def test_search_by_title_success(self, task_manager: TaskManager, user_id: str, title: str):
        await task_manager.add_task("1", "Active 1")
        await task_manager.add_task("1", "Active 2")
        await task_manager.add_task("1", "Pass Exam")
        await task_manager.add_task("1", "Pass Homeworks")
        attempt1 = await task_manager.search_by_title(user_id, title)
        attempt2 = await task_manager.search_by_title(user_id, title)
        assert len(attempt1) == 2
        assert len(attempt2) == 2
        assert await task_manager.search_by_title("1", "Nothing") == []


    @pytest.mark.parametrize(
        "user_id, title, expected_error",
        [("1", None, EmptyTitleError)])

    async def test_search_by_title_success(self, task_manager: TaskManager, user_id: str, title: str, expected_error):
        await task_manager.add_task("1", "Active")
        with pytest.raises(expected_error):
            await task_manager.search_by_title(user_id, title)



    async def test_get_user_stats_empty(self, task_manager: TaskManager):
        stats = await task_manager.get_user_stats("1")
        assert stats == UserStats(total_tasks=0, done_tasks=0, active_tasks=0, overdue_tasks=0)



    async def test_get_user_stats_mixed(self, task_manager: TaskManager):
        await task_manager.add_task("1", "Active")
        task_done = await task_manager.add_task("1", "Done")
        await task_manager.toggle_status(task_done.user_id, task_done.id)
        await task_manager.add_task("1", "Overdue", deadline="2020-01-01")
        await task_manager.add_task("2", "Other user task")

        stats = await task_manager.get_user_stats("1")
        assert stats == UserStats(total_tasks=3, done_tasks=1, active_tasks=2, overdue_tasks=1)