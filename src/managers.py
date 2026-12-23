from src.storage.tasks_storage import TaskRepositorySql
from src.tasks_manager import TaskManager
from src.utilis.config import settings
from src.storage.user_storage import UserRepositorySql
from src.user.user_manager import UserManager


task_storage = TaskRepositorySql(settings.DB_URL)
task_manager = TaskManager(task_storage)

user_storage = UserRepositorySql(settings.DB_URL)
user_manager = UserManager(user_storage)