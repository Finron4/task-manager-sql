import pytest
from src.models.tasks_exceptions import UserAlreadyExistsError
from src.models.task_model import TaskItem, now_str
from src.models.enums import TaskPriority
from src.storage.tasks_storage import AsyncTaskStorage
from src.tasks_manager import TaskManager
from src.storage.user_storage import UserRepository
from datetime import date
from src.user.user_manager import UserManager
from src.user.user_model import User
from src.storage.tasks_storage import TaskRepositorySql
from src.storage.user_storage import UserRepositorySql
import os
from dotenv import load_dotenv


load_dotenv()
TEST_DB_DSN = os.getenv("TEST_DATABASE_URL")
if not TEST_DB_DSN:
    raise RuntimeError("TEST_DATABASE_URL is not set in .env")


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


class FakeUserStorage(UserRepository):
    def __init__(self):
        self.users: dict[int, User] = {}
        self._key_user_id = 1

    async def connect(self):...
    async def disconnect(self):...

    async def add_user(self, username, password_hash, user_id, telegram_id = None) -> User:
        for user in self.users.values():
            if user.username == username:
                raise UserAlreadyExistsError()
        user = User(username=username, password_hash=password_hash, user_id=user_id)
        self.users[self._key_user_id] = user
        self._key_user_id += 1
        return user

    async def find_user_by_id(self, user_id: str) -> User | None:
        for user in self.users.values():
            if user.user_id == user_id:
                return user
        return None

    async def find_user_by_username(self, username: str) -> User | None:
        for user in self.users.values():
            if username.lower() == user.username.lower():
                return user
        return None

    async def delete_user(self, user_id: str) -> User | None:
        for idx, user in self.users.items():
            if user.user_id == user_id:
                del self.users[idx]
                return user
        return None


@pytest.fixture(scope="function")
def task_manager() -> TaskManager:
    storage = FakeStorageAsync()
    manager = TaskManager(storage)
    return manager


@pytest.fixture(scope="function")
def user_manager() -> UserManager:
    storage = FakeUserStorage()
    manager = UserManager(storage)
    return manager


@pytest.fixture(scope="function")
def sample_tasks() -> list[TaskItem]:
    today = date.today().isoformat()
    t1 = TaskItem(id=1, user_id="1", deadline="2021-01-10", title="title 1")
    t2 = TaskItem(id=2, user_id="1", deadline="2027-01-10", title="title 2")
    t3 = TaskItem(id=3, user_id="2", deadline="2022-01-10", done=True, title="title 3")
    t4 = TaskItem(id=4, user_id="3", deadline=today, title="title 4")
    t5 = TaskItem(id=5, user_id="4", title="title 5")
    return [t1, t2, t3, t4, t5]


@pytest.fixture(scope="function")
async def db_user_connection():
    storage = UserRepositorySql(TEST_DB_DSN)
    await storage.connect()
    async with storage.pool.acquire() as conn:
        await conn.execute("TRUNCATE TABLE users RESTART IDENTITY CASCADE;")
    yield storage
    await storage.disconnect()


@pytest.fixture(scope="function")
async def db_task_connection():
    storage = TaskRepositorySql(TEST_DB_DSN)
    await storage.connect()
    async with storage.pool.acquire() as conn:
        await conn.execute("TRUNCATE TABLE tasks RESTART IDENTITY;")
    yield storage
    await storage.disconnect()
