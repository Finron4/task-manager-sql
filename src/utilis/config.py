HASH_ALGORITHM = "sha256"
SALT_LENGTH = 16
HASH_SEPARATOR = ":"

MIN_USERNAME_LENGTH = 4
MIN_PASSWORD_LENGTH = 8
ALLOWED_STATUSES = ("all", "done", "active", "overdue")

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