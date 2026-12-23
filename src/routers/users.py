from fastapi import APIRouter
from src.schemas import UserCreate, UserOut, TokenOut
from src.managers import user_manager
from src.utilis.jwt_token import create_access_token

users_router = APIRouter()


@users_router.post("/users", status_code=201, response_model=UserOut)
async def register_user(user: UserCreate):
    return await user_manager.register_new_user(user.username, user.password)


@users_router.post("/login", response_model=TokenOut)
async def login_user(user: UserCreate):
    log_user = await user_manager.login(user.username, user.password)
    token = create_access_token(log_user.user_id)
    return TokenOut(access_token=token)