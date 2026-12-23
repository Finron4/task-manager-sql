import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    HASH_ALGORITHM: str = "sha256"
    SALT_LENGTH: int = 16
    HASH_SEPARATOR: str = ":"
    MIN_USERNAME_LENGTH: int = 4
    MIN_PASSWORD_LENGTH: int = 8
    ALLOWED_STATUSES: tuple[str, ...] = ("all", "done", "active", "overdue")
    DB_URL: str | None = os.getenv("DATABASE_URL")
    SECRET_KEY: str | None = os.getenv("SECRET_KEY")

def text_validate(string: str) -> bool:
    """ФУНКЦИЯ ДЛЯ ВАЛИДАЦИИ ТЕКСТА"""
    if not isinstance(string, str) or not string.strip():
        return False
    return True

def num_validate(number: int) -> bool:
    """ФУНКЦИЯ ДЛЯ ВАЛИДАЦИИ ID / ЧИСЕЛ"""
    if not isinstance(number, int) or isinstance(number, (float, bool)):
        return False
    if number <= 0:
        return False
    return True


if not Settings.DB_URL:
    raise RuntimeError("DATABASE_URL is not set in .env")

if not Settings.SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not set in .env")

settings = Settings()