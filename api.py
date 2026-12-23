from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from src.models.tasks_exceptions import TaskError, TaskNotFoundError, PermissionDeniedError, UserAlreadyExistsError, LoginError, UserError
from src.routers.tasks import tasks_router
from src.routers.users import users_router
from src.managers import task_storage, user_storage

@asynccontextmanager
async def lifespan(app: FastAPI):
    await task_storage.connect()
    await user_storage.connect()
    print("DATABASE CONNECTED")
    yield
    await task_storage.disconnect()
    await user_storage.disconnect()
    print("DATABASE DISCONNECTED")

app = FastAPI(lifespan=lifespan)
app.include_router(tasks_router)
app.include_router(users_router)

@app.exception_handler(TaskNotFoundError)
async def task_not_found_handler(request: Request, error: TaskNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(error)})

@app.exception_handler(PermissionDeniedError)
async def permission_denied_handler(request: Request, error: PermissionDeniedError):
    return JSONResponse(status_code=403, content={"detail": str(error)})

@app.exception_handler(TaskError)
async def task_error_handler(request: Request, error: TaskError):
    return JSONResponse(status_code=400, content={"detail": str(error)})

@app.exception_handler(UserAlreadyExistsError)
async def user_already_exists_handler(request: Request, error: UserAlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": str(error)})

@app.exception_handler(LoginError)
async def login_error_handler(request: Request, error: LoginError):
    return JSONResponse(status_code=401, content={"detail": str(error)})

@app.exception_handler(UserError)
async def user_error_handler(request: Request, error: UserError):
    return JSONResponse(status_code=400, content={"detail": str(error)})
