from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from src.models.tasks_exceptions import TaskError, TaskNotFoundError, PermissionDeniedError
from src.routers.tasks import tasks_router
from src.managers import task_storage

@asynccontextmanager
async def lifespan(app: FastAPI):
    await task_storage.connect()
    print("STARTING DATABASE")
    yield
    await task_storage.disconnect()
    print("FINISHED DATABASE")

app = FastAPI(lifespan=lifespan)
app.include_router(tasks_router)

@app.exception_handler(TaskNotFoundError)
async def task_not_found_handler(request: Request, error: TaskNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(error)})

@app.exception_handler(PermissionDeniedError)
async def permission_denied_handler(request: Request, error: PermissionDeniedError):
    return JSONResponse(status_code=403, content={"detail": str(error)})

@app.exception_handler(TaskError)
async def task_error_handler(request: Request, error: TaskError):
    return JSONResponse(status_code=400, content={"detail": str(error)})
