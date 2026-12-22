from src.models import TaskItem
from src.utilis.config import text_validate
from src.user.user_stats import UserStats
from src.models.tasks_exceptions import EmptyTitleError, TaskNotFoundError, PermissionDeniedError, InvalidStatusError
from src.storage.tasks_storage import AsyncTaskStorage
from src.models.enums import TaskPriority
from src.utilis.config import settings

class TaskManager:
    def __init__(self, storage: AsyncTaskStorage) -> None:
        self.storage = storage

    async def _get_user_task(self, user_id: str, task_id: int) -> TaskItem:
        """ПОИСК ЗАДАЧИ ПО ID"""
        task = await self.storage.get_task_by_id(task_id)
        if task is None:
            raise TaskNotFoundError(f"[TASK: {task_id}] Not found")
        if task.user_id != user_id:
            raise PermissionDeniedError(f"[TASK: {task_id}] You have not got permission to check this task")
        return task

    async def get_user_tasks(self, user_id: str, status: str = "all") -> list[TaskItem]:
        """ПОЛУЧЕНИЕ ЗАДАЧ ПОЛЬЗОВАТЕЛЯ С ФИЛЬТРОМ (all / done / active / overdue)"""
        if not text_validate(status):
            raise EmptyTitleError("Status must be string format")
        status = status.lower().strip()
        if status not in settings.ALLOWED_STATUSES:
            raise InvalidStatusError(f"Error: {status} is not allowed")
        user_tasks = await self.storage.get_tasks(user_id)
        match status:
            case "all":
                return user_tasks
            case "done":
                return [task for task in user_tasks if task.done]
            case "active":
                return [task for task in user_tasks if not task.done]
            case "overdue":
                return [task for task in user_tasks if task.is_overdue]
            case _:
                raise InvalidStatusError(f"Error: {status} is not allowed")

    async def add_task(self, user_id: str, title: str, deadline: str | None = None, priority: TaskPriority | str = TaskPriority.MEDIUM) -> TaskItem:
        """ДОБАВЛЕНИЕ ЗАДАЧИ + ЗАПИСЬ В ФАЙЛ"""
        if not text_validate(title):
            raise EmptyTitleError()
        title = title.strip()
        if deadline is not None:
            deadline = deadline.strip() or None
        if deadline is not None:
            TaskItem.validate_deadline(deadline)
        return await self.storage.add_task(user_id, title, deadline, priority)

    async def toggle_status(self, user_id: str, task_id: int) -> TaskItem:
        """ОТМЕТКА О ВЫПОЛНЕНИИ ЗАДАЧИ"""
        task = await self._get_user_task(user_id, task_id)
        task.done = not task.done
        updated = await self.storage.update_task(task)
        if updated is None:
            raise TaskNotFoundError(f"[TASK: {task_id}] Not found")
        return updated

    async def edit_task(self, user_id: str, task_id: int, new_title: str, deadline: str | None, priority: TaskPriority | str | None = None) -> TaskItem:
        """РЕДАКТИРОВАНИЕ НАЗВАНИЯ"""
        if not text_validate(new_title):
            raise EmptyTitleError("Please enter a valid title")
        if deadline is not None:
            deadline = deadline.strip() or None
        if deadline is not None:
            TaskItem.validate_deadline(deadline)
        new_title = new_title.strip()
        task = await self._get_user_task(user_id, task_id)
        task.title = new_title
        task.deadline = deadline
        if priority is not None:
            task.priority = TaskPriority(priority)
        update_task = await self.storage.update_task(task)
        if update_task is None:
            raise TaskNotFoundError(f"[TASK: {task_id}] Not found")
        return update_task

    async def delete_task(self, user_id: str, task_id: int) -> TaskItem:
        """УДАЛЕНИЕ ЗАДАЧИ"""
        await self._get_user_task(user_id, task_id)
        deleted_task = await self.storage.delete_task(task_id)
        if deleted_task is None:
            raise TaskNotFoundError(f"[TASK: {task_id}] Not found")
        return deleted_task

    async def delete_all_tasks(self, user_id: str) -> int:
        """УДАЛЕНИЕ ВСЕХ ЗАДАЧ КОНКРЕТНОГО ПОЛЬЗОВАТЕЛЯ"""
        return await self.storage.delete_all_tasks(user_id)

    async def delete_all_completed_tasks(self, user_id: str) -> int:
        """УДАЛЕНИЕ ВСЕХ ЗАВЕРШЕННЫХ ЗАДАЧ ПОЛЬЗОВАТЕЛЯ"""
        return await self.storage.delete_completed_tasks(user_id)

    async def search_by_title(self, user_id: str, title: str) -> list[TaskItem]:
        """ПОИСК ЗАДАЧ ПО ОБЩЕМУ СЛОВУ"""
        if not text_validate(title):
            raise EmptyTitleError("Please enter a valid title")
        user_tasks = await self.storage.get_tasks(user_id)
        keyword = title.lower().strip()
        return [task for task in user_tasks if keyword in task.title.lower()]

    async def get_user_stats(self, user_id: str) -> UserStats:
        """(ОБЪЕКТ не словарь) СТАТИСТИКА ПОЛЬЗОВАТЕЛЯ (ВЫПОЛНЕНО, В РАБОТЕ, ВСЕГО, ПРОСРОЧЕНО)"""
        user_tasks = await self.storage.get_tasks(user_id)
        total = len(user_tasks)
        overdue = len([task for task in user_tasks if task.is_overdue])
        done = len([task for task in user_tasks if task.done])
        active = total - done
        user_stats = UserStats(total_tasks=total, done_tasks=done, active_tasks=active, overdue_tasks=overdue)
        return user_stats