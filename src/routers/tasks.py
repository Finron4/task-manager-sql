from fastapi import APIRouter
from src.managers import task_manager
from src.schemas import TaskCreate

tasks_router = APIRouter()

@tasks_router.get("/tasks")
async def get_tasks(user_id: str, status: str = "all"):
    return await task_manager.get_user_tasks(user_id, status)


@tasks_router.post("/tasks", status_code=201)
async def create_task(user_id: str, task: TaskCreate):
    return await task_manager.add_task(user_id=user_id, title=task.title, deadline=task.deadline, priority=task.priority)


@tasks_router.delete("/tasks/completed")
async def delete_completed_tasks(user_id: str):
    count = await task_manager.delete_all_completed_tasks(user_id)
    return {"deleted": count}


@tasks_router.delete("/tasks/{task_id}", status_code=204)
async def delete_task(user_id: str, task_id: int):
    await task_manager.delete_task(user_id=user_id, task_id=task_id)


@tasks_router.delete("/tasks")
async def delete_all_tasks(user_id: str):
    count = await task_manager.delete_all_tasks(user_id)
    return {"deleted": count}


@tasks_router.patch("/tasks/{task_id}/toggle")
async def toggle_task(user_id: str, task_id: int):
    return await task_manager.toggle_status(user_id=user_id, task_id=task_id)


@tasks_router.put("/tasks/{task_id}")
async def edit_task(user_id: str, task_id: int, task: TaskCreate):
    return await task_manager.edit_task(
        user_id=user_id,
        task_id=task_id,
        new_title=task.title,
        deadline=task.deadline,
        priority=task.priority)


@tasks_router.get("/tasks/stats")
async def get_task_stats(user_id: str):
    return await task_manager.get_user_stats(user_id)


@tasks_router.get("/tasks/search")
async def search_tasks_by_name(user_id: str, title: str):
    return await task_manager.search_by_title(user_id=user_id, title=title)