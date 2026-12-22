from pydantic import BaseModel
from src.models.enums import TaskPriority


class TaskCreate(BaseModel):
    title: str
    deadline: str | None = None
    priority: TaskPriority = TaskPriority.MEDIUM