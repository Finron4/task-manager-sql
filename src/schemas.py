from pydantic import BaseModel
from src.models.enums import TaskPriority


class TaskCreate(BaseModel):
    title: str
    deadline: str | None = None
    priority: TaskPriority = TaskPriority.MEDIUM

class UserCreate(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    username: str
    user_id: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"