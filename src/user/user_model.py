from dataclasses import dataclass, field
from src.utilis.id_generator import GenerateID
from src.models.tasks_exceptions import InvalidUserNameError, PasswordError
from src.utilis.config import settings

@dataclass
class User:
    username: str
    password_hash: str
    user_id: str = field(default_factory=GenerateID.generate_random_id)
    telegram_id: int | None = None

    def __post_init__(self):
        self.username = self.username.strip()
        self.validate_username(self.username)

    @staticmethod
    def validate_username(username: str) -> bool:
        if not isinstance(username, str) or not username.strip():
            raise InvalidUserNameError("Invalid username")
        username = username.strip()
        if len(username) < settings.MIN_USERNAME_LENGTH:
            raise InvalidUserNameError("Name is too short")
        return True

    @staticmethod
    def validate_password(password: str) -> bool:
        if not isinstance(password, str) or not password.strip():
            raise PasswordError("Invalid password")
        if len(password) < settings.MIN_PASSWORD_LENGTH:
            raise PasswordError("Password is too short")
        return True