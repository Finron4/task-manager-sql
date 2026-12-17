import pytest
from src.models.models import TaskItem, now_str
from src.models.enums import TaskPriority
from src.storage.db_storage import AsyncTaskStorage
from src.tasks_manager import TaskManager


class FakeStorageAsync(AsyncTaskStorage):
    def __init__(self):
        self.tasks: dict[int, TaskItem] = {}
        self._next_task_id = 1

    async def connect(self) -> None:...
    async def disconnect(self) -> None:...

    async def add_task(self, user_id: str, title: str, deadline: str | None = None, priority: TaskPriority | str = TaskPriority.MEDIUM) -> TaskItem:
        task = TaskItem(id=self._next_task_id, user_id=user_id, title=title, deadline=deadline, created_at=now_str(), priority=TaskPriority(priority), done=False)
        self.tasks[self._next_task_id] = task
        self._next_task_id += 1
        return task

    async def get_tasks(self, user_id: str) -> list[TaskItem]:
        tasks_list = [task for task in self.tasks.values() if task.user_id == user_id]
        sorted_tasks_list = sorted(tasks_list, key=lambda task: task.id)
        return sorted_tasks_list

    async def get_task_by_id(self, task_id: int) -> TaskItem | None:
        task = self.tasks.get(task_id, None)
        return task

    async def update_task(self, task: TaskItem) -> TaskItem | None:
        if task.id not in self.tasks:
            return None
        self.tasks[task.id] = task
        return task

    async def delete_task(self, task_id: int) -> TaskItem | None:
        deleted_task = self.tasks.pop(task_id, None)
        return deleted_task

    async def delete_all_tasks(self, user_id: str) -> int:
        idx_delete_tasks = [task_id for task_id, task in self.tasks.items() if task.user_id == user_id]
        for task_id in idx_delete_tasks:
            del self.tasks[task_id]
        return len(idx_delete_tasks)

    async def delete_completed_tasks(self, user_id: str) -> int:
        idx_to_delete_tasks = [task_id for task_id, task in self.tasks.items() if task.user_id == user_id and task.done]
        for task_id in idx_to_delete_tasks:
            del self.tasks[task_id]
        return len(idx_to_delete_tasks)

@pytest.fixture()
def task_manager() -> TaskManager:
    storage = FakeStorageAsync()
    manager = TaskManager(storage)
    return manager