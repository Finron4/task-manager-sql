from dataclasses import FrozenInstanceError
from src.models.enums import TaskPriority
from src.models.task_model import TaskItem
from src.user.user_model import User
from src.user.user_stats import UserStats
import pytest

class TestTaskItem:
    def test_is_overdue(self, sample_tasks: list[TaskItem]):
        t1, t2, t3, t4, t5 = sample_tasks
        assert t1.is_overdue is True
        assert t2.is_overdue is False
        assert t3.is_overdue is False
        assert t4.is_overdue is False


    def test_default(self, sample_tasks: list[TaskItem]):
        t1, t2, t3, t4, t5 = sample_tasks
        assert t1.done is False
        assert t1.priority == TaskPriority.MEDIUM
        assert t2.done is False
        assert t2.priority == TaskPriority.MEDIUM
        assert t3.priority == TaskPriority.MEDIUM
        assert t5.done is False
        assert t5.deadline is None



class TestUser:
    def test_user_defined(self):
        u1 = User(username="User 1", password_hash="password")
        assert u1.user_id is not None
        assert u1.telegram_id is None


class TestUserStats:
    def test_user_stats_change(self):
        stats = UserStats(total_tasks=3, done_tasks=2, active_tasks=1)
        with pytest.raises(FrozenInstanceError):
            stats.done_tasks = 1