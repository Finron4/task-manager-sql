import asyncpg
from abc import ABC, abstractmethod
from src.models.tasks_exceptions import UserAlreadyExistsError
from src.user.user_model import User


class UserRepository(ABC):
    @abstractmethod
    async def connect(self) -> None:
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        pass

    @abstractmethod
    async def add_user(self, username, password_hash, user_id, telegram_id) -> User:
        pass

    @abstractmethod
    async def find_user_by_id(self, user_id: str) -> User | None:
        pass

    @abstractmethod
    async def find_user_by_username(self, username: str) -> User | None:
        pass

    @abstractmethod
    async def delete_user(self, user_id: str) -> User | None:
        pass



class UserRepositorySql(UserRepository):
    def __init__(self, db_url: str) -> None:
        self.db_url = db_url
        self.pool = None

    async def connect(self) -> None:
        self.pool = await asyncpg.create_pool(dsn=self.db_url,
                                              min_size=1,
                                              max_size=5,
                                              command_timeout=60)
        async with self.pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT,
                telegram_id TEXT
                );""")

    async def disconnect(self) -> None:
        if self.pool:
            await self.pool.close()

    async def add_user(self, username, password_hash, user_id, telegram_id) -> User:
        async with self.pool.acquire() as conn:
            try:
                user = await conn.fetchrow(""" 
                    INSERT INTO users (user_id, username, password_hash, telegram_id)
                    VALUES ($1, $2, $3, $4)
                    RETURNING username, password_hash, user_id, telegram_id""",
                    user_id, username, password_hash, telegram_id)
                return User(**dict(user))
            except asyncpg.UniqueViolationError: # Перехватываем ошибку от бд и меняем на свою
                raise UserAlreadyExistsError("User already exists")

    async def find_user_by_id(self, user_id: str) -> User | None:
        async with self.pool.acquire() as conn:
            user = await conn.fetchrow(""" 
            SELECT user_id, username, password_hash, telegram_id
            FROM users
            WHERE user_id = $1""",
            user_id)
            if user is None:
                return None
            return User(**dict(user))

    async def find_user_by_username(self, username: str) -> User | None:
        async with self.pool.acquire() as conn:
            user = await conn.fetchrow(""" 
            SELECT user_id, username, password_hash, telegram_id
            FROM users
            WHERE username = $1
            """, username)
            if user is None:
                return None
            return User(**dict(user))

    async def delete_user(self, user_id: str) -> User | None:
        async with self.pool.acquire() as conn:
            user = await conn.fetchrow(""" 
            DELETE FROM users
            WHERE user_id = $1
            RETURNING user_id, username, password_hash, telegram_id""",
            user_id)
            if user is None:
                return None
            return User(**dict(user))