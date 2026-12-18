import asyncpg
from abc import ABC, abstractmethod
from src.models.task_model import TaskItem, now_str
from src.models.enums import TaskPriority

class AsyncTaskStorage(ABC):
    """Асинхронный интерфейс хранилища для БД"""

    @abstractmethod
    async def connect(self) -> None:
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        pass

    @abstractmethod
    async def add_task(self, user_id: str, title: str, deadline: str | None = None, priority: TaskPriority | str = TaskPriority.MEDIUM) -> TaskItem:
        pass

    @abstractmethod
    async def get_tasks(self, user_id: str) -> list[TaskItem]:
        pass

    @abstractmethod
    async def get_task_by_id(self, task_id: int) -> TaskItem | None:
        pass

    @abstractmethod
    async def update_task(self, task: TaskItem) -> TaskItem | None:
        pass

    @abstractmethod
    async def delete_task(self, task_id: int) -> TaskItem | None:
        pass

    @abstractmethod
    async def delete_all_tasks(self, user_id: str) -> int:
        pass

    @abstractmethod
    async def delete_completed_tasks(self, user_id: str) -> int:
        pass


class PostgresSqlStorage(AsyncTaskStorage):
    def __init__(self, db_url: str) -> None:
        self.db_url = db_url
        self.pool = None

    async def connect(self) -> None:
        self.pool = await asyncpg.create_pool(
            self.db_url,
            min_size=1,
            max_size=5,
            command_timeout=60,
            statement_cache_size=0)

        async with self.pool.acquire() as conn:
            await conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                user_id TEXT NOT NULL,
                title TEXT NOT NULL, 
                done BOOLEAN NOT NULL DEFAULT FALSE, 
                created_at VARCHAR(10) NOT NULL,
                deadline VARCHAR(10),
                priority TEXT NOT NULL DEFAULT 'medium'
            );""")
            await conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tasks_user_id ON tasks(user_id);""")

    async def disconnect(self) -> None:
        if self.pool:
            await self.pool.close()

    async def add_task(self, user_id: str, title: str, deadline: str | None = None, priority: TaskPriority | str = TaskPriority.MEDIUM) -> TaskItem:
        async with self.pool.acquire() as conn:
            created_at = now_str()
            row = await conn.fetchrow("""
                INSERT INTO tasks (user_id, title, done, created_at, deadline, priority)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id, user_id, title, done, created_at, deadline, priority
                """,
                user_id, title, False, created_at, deadline, priority
                )
            return TaskItem(**dict(row))

    async def get_tasks(self, user_id: str) -> list[TaskItem]:
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT id, user_id, title, done, created_at, deadline, priority
                FROM tasks
                WHERE user_id = $1
                ORDER BY id;
                """, user_id)
        return [TaskItem(**dict(row)) for row in rows]

    async def get_task_by_id(self, task_id: int) -> TaskItem | None:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(""" 
                     SELECT id, user_id, title, done, created_at, deadline, priority
                     FROM tasks
                     WHERE id = $1""", task_id)
            return TaskItem(**dict(row)) if row else None

    async def update_task(self, task: TaskItem) -> TaskItem | None:
        async with self.pool.acquire() as conn:
            task_updated = await conn.fetchrow(""" 
                 UPDATE tasks
                 SET title = $1, done = $2, deadline = $3, priority = $4
                 WHERE id = $5
                 RETURNING  id, user_id, title, done, created_at, deadline, priority""",
                task.title, task.done, task.deadline, task.priority, task.id)
        if task_updated is None:
            return None
        return TaskItem(**dict(task_updated))

    async def delete_task(self, task_id: int) -> TaskItem | None:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(""" 
                DELETE FROM tasks
                WHERE id = $1
                RETURNING  id, user_id, title, done, created_at, deadline, priority""", task_id)
        if row is None:
            return None
        return TaskItem(**dict(row))

    async def delete_all_tasks(self, user_id: str) -> int:
        async with self.pool.acquire() as conn:
            status = await conn.execute(""" 
                DELETE FROM tasks
                WHERE user_id = $1""",
                user_id)
            return int(status.split()[-1])

    async def delete_completed_tasks(self, user_id: str) -> int:
        async with self.pool.acquire() as conn:
            status = await conn.execute(""" 
            DELETE FROM tasks
            WHERE user_id = $1 AND done = $2""",
            user_id, True)
        return int(status.split()[-1])



