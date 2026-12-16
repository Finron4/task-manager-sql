import pytest
from models import TaskPriority
from src.models.tasks_exceptions import EmptyTitleError, PermissionDeniedError, InvalidDeadlineError, TaskNotFoundError, EmptyTitleError
from tasks_manager import TaskManager
import pytest
from utilis import password_hash

"""
Позитивный сценарий (Happy Path)
Граничные случаи и валидация
Безопасность и изоляция
"""

@pytest.mark.parametrize(
    "user_id, title, deadline, priority",
    [
        ("123", "Make a dinner", None, TaskPriority.MEDIUM),
        ("123", "Pass Homework", "2027-01-01", "high"),
        ("321", "Pass Exams", None, TaskPriority.MEDIUM),
        ("123", "    Play the guitar   ", None, TaskPriority.HIGH),
        ("321", "Make a dinner", None, "low")])
async def test_add_task_success(task_manager, user_id, title, deadline, priority):
    task = await task_manager.add_task(user_id=user_id, title=title, deadline=deadline, priority=priority)
    assert task.title == title.strip()
    assert task.deadline == deadline
    assert task.priority == priority



@pytest.mark.parametrize(
    "user_id, title, deadline, priority, expected_error",
    [
        ("123", "", None, TaskPriority.MEDIUM, EmptyTitleError),
        ("123", "    ", None, TaskPriority.MEDIUM, EmptyTitleError),
        ("23", "asdasd", "123", TaskPriority.MEDIUM, InvalidDeadlineError),
        ("23", "asdasd", "2026-30", TaskPriority.MEDIUM, InvalidDeadlineError),
        ("123", "Valid title", None, "nice", ValueError)])
async def test_add_task_negative(task_manager, user_id, title, deadline, priority, expected_error):
    with pytest.raises(expected_error):
        await task_manager.add_task(user_id=user_id, title=title, deadline=deadline, priority=priority)
