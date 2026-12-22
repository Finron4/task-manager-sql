from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from src.storage.tasks_storage import TaskRepositorySql
from src.utilis.config import settings
from src.tasks_manager import TaskManager
from src.models.tasks_exceptions import TaskError, TaskNotFoundError, PermissionDeniedError
from src.schemas import TaskCreate

storage = TaskRepositorySql(settings.DB_URL)
manager = TaskManager(storage)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await storage.connect()
    print("STARTING DATABASE")
    yield
    await storage.disconnect()
    print("FINISHED DATABASE")

app = FastAPI(lifespan=lifespan)

@app.get("/tasks")
async def get_tasks(user_id: str, status: str = "all"):
    try:
        return await manager.get_user_tasks(user_id, status)
    except (TaskError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.post("/tasks", status_code=201)
async def create_task(user_id: str, task: TaskCreate):
    try:
        return await manager.add_task(user_id=user_id, title=task.title, deadline=task.deadline, priority=task.priority)
    except (TaskError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.delete("/tasks/{task_id}")
async def delete_task(user_id: str, task_id: int):
    try:
        await manager.delete_task(user_id=user_id, task_id=task_id)
    except TaskNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except PermissionDeniedError as error:
        raise HTTPException(status_code=403, detail=str(error))
    except (TaskError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error))

