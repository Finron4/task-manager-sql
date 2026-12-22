from src.storage.tasks_storage import TaskRepositorySql
from src.tasks_manager import TaskManager
from src.utilis.config import settings

task_storage = TaskRepositorySql(settings.DB_URL)
task_manager = TaskManager(task_storage)