import asyncio
import os
from dotenv import load_dotenv
from pathlib import Path
from src.storage.db_storage import PostgresSqlStorage
from src.tasks_manager import TaskManager
from src.console import main
from src.storage.user_storage import UserRepositorySql
from src.user.user_manager import UserManager

"""ТОЧКА ВХОДА"""

"""
TODO LIST

Telegram-бот 
FastAPI
"""

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

async def start():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL Not found in .env")
    storage = PostgresSqlStorage(db_url)
    user_storage = UserRepositorySql(db_url)
    await storage.connect()
    await user_storage.connect()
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