from src.storage.user_storage import UserRepository
from src.user.user_model import User
from src.models.tasks_exceptions import UserNotFound, UserAlreadyExistsError, LoginError
from src.utilis.password_hash import PasswordHash
from src.utilis.id_generator import GenerateID

class UserManager:
    def __init__(self, storage: UserRepository):
        self.storage = storage

    async def _get_user_by_id(self, user_id: str) -> User:
        user = await self.storage.find_user_by_id(user_id)
        if user is None:
            raise UserNotFound("User not found")
        return user

    async def register_new_user(self, username: str, password: str, telegram_id = None) -> User:
        username = username.strip()
        existing = await self.storage.find_user_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError("User already exists")
        User.validate_username(username)
        User.validate_password(password)
        password_hash = PasswordHash.hash_password(password)
        user_id = GenerateID.generate_random_id()
        user = await self.storage.add_user(username, password_hash, user_id, telegram_id)
        return user

    async def login(self, username: str, password:str) -> User:
        User.validate_username(username)
        username = username.strip()
        user = await self.storage.find_user_by_username(username)
        if user is None:
            raise UserNotFound("User not found")
        if not PasswordHash.verify_password(password, user.password_hash):
            raise LoginError("Incorrect password or username")
        return user

    async def delete_user(self, user_id: str) -> User | None:
        existing = await self._get_user_by_id(user_id)
        deleted = await self.storage.delete_user(existing.user_id)
        return deleted
