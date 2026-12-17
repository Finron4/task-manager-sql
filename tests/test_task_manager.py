from models import TaskPriority
from src.models.tasks_exceptions import PermissionDeniedError, InvalidDeadlineError, TaskNotFoundError, EmptyTitleError
from tasks_manager import TaskManager
import pytest

"""
Позитивный сценарий
Негативный сценарий

Безопасность и изоляция
"""

@pytest.mark.parametrize(
    "user_id, title, deadline, priority",
    [   ("123", "Make a dinner", None, TaskPriority.MEDIUM),
        ("123", "Pass Homework", "2027-01-01", "high"),
        ("321", "Pass Exams", None, TaskPriority.MEDIUM),
        ("123", "    Play the guitar   ", None, TaskPriority.HIGH),
        ("321", "Make a dinner", None, "low")])

async def test_add_task_success(task_manager: TaskManager, user_id: str, title: str, deadline:str | None, priority):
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

async def test_add_task_negative(task_manager: TaskManager, user_id: str, title: str, deadline: str | None, priority, expected_error):
    with pytest.raises(expected_error):
        await task_manager.add_task(user_id=user_id, title=title, deadline=deadline, priority=priority)



@pytest.mark.parametrize(
    "user_id, status, expected_count",
    [   ("123", "all", 3),
        ("123", "done", 1),
        ("321", "all", 1),
        ("321", "overdue", 1)])

async def test_get_user_tasks_success(task_manager: TaskManager, user_id: str, status: str, expected_count: int):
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

async def test_get_user_tasks_negative(task_manager: TaskManager, user_id: str, status: str, expected_error):
    with pytest.raises(expected_error):
        await task_manager.get_user_tasks(user_id=user_id, status=status)



@pytest.mark.parametrize(
    "user_id, task_id",
    [   ("1", 1),
        ("1", 2),
        ("1", 3),
    ])
async def test_toggle_status_success(task_manager: TaskManager, user_id: str, task_id: int):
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

async def test_toggle_status_negative(task_manager: TaskManager, user_id: str, task_id, expected_error):
    await task_manager.add_task("1", "Active 1")
    with pytest.raises(expected_error):
        await task_manager.toggle_status(user_id, task_id)


@pytest.mark.parametrize(
    "user_id, task_id, new_title, deadline, priority",
    [   ("1", 1, "Hello", None, TaskPriority.MEDIUM),
        ("1", 2, "Hello", "2027-01-01", None),
        ("1", 1, "Pass", None, TaskPriority.HIGH)])

async def test_edit_task_success(task_manager: TaskManager, user_id: str, task_id, new_title, deadline, priority):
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

async def test_edit_task_negative(task_manager: TaskManager, user_id: str, use_existing_task,
                                  new_title, deadline, priority, expected_error):
    t1 = await task_manager.add_task("1", "Active 1")
    target_id = t1.id if use_existing_task else 999999
    with pytest.raises(expected_error):
        await task_manager.edit_task(user_id, target_id, new_title, deadline, priority)



@pytest.mark.parametrize(
    "user_id, task_id",
    [   ("1", 1),
        ("1", 2)])

async def test_delete_task_success(task_manager: TaskManager, user_id: str, task_id:int):
    await task_manager.add_task("1", "Active 1")
    await task_manager.add_task("1", "Active 2")
    assert await task_manager.delete_task(user_id, task_id)



@pytest.mark.parametrize(
    "user_id, use_existing_task, expected_error",
    [   ("1", False, TaskNotFoundError),
        ("2", True, PermissionDeniedError),
        ("2", False, TaskNotFoundError)])

async def test_delete_task_negative(task_manager: TaskManager, user_id: str, use_existing_task: bool, expected_error):
    t1 = await task_manager.add_task("1", "Active 1")
    target_id = t1.id if use_existing_task else 999999
    with pytest.raises(expected_error):
        await task_manager.delete_task(user_id, target_id)




