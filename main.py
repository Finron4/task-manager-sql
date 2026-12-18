import asyncio
from src.storage.tasks_storage import PostgresSqlStorage
from src.tasks_manager import TaskManager
from src.console import main
from src.storage.user_storage import UserRepositorySql
from src.user.user_manager import UserManager
from src.utilis.config import Settings

"""
TODO LIST
Telegram-бот 
FastAPI
"""


async def start():
    if not Settings.DB_URL:
        raise RuntimeError("DATABASE_URL не задан в .env файле")
    storage = PostgresSqlStorage(Settings.DB_URL)
    user_storage = UserRepositorySql(Settings.DB_URL)
    await asyncio.gather(user_storage.connect(), storage.connect())
    print("DB connected")
    try:
        task_manager = TaskManager(storage)
        user_manager = UserManager(user_storage)
        await main(task_manager, user_manager)
    finally:
        await storage.disconnect()
        await user_storage.disconnect()
        print("DB disconnected")

if __name__ == "__main__":
    asyncio.run(start())