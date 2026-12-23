from fastapi import APIRouter, Depends
from src.schemas import UserCreate, UserOut, TokenOut
from src.managers import user_manager
from src.utilis.jwt_token import create_access_token
from src.dependencies import get_current_user


users_router = APIRouter()


@users_router.post("/users", status_code=201, response_model=UserOut)
async def register_user(user: UserCreate):
    return await user_manager.register_new_user(user.username, user.password)


@users_router.post("/login", response_model=TokenOut)
async def login_user(user: UserCreate):
    log_user = await user_manager.login(user.username, user.password)
    token = create_access_token(log_user.user_id)
    return TokenOut(access_token=token)

@users_router.get("/me")
async def read_users_me(user_id: str = Depends(get_current_user)):
    return {"user_id": user_id}