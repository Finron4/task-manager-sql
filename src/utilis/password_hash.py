from hashlib import pbkdf2_hmac
import os
from src.utilis.config import settings


class PasswordHash:

    @staticmethod
    def generate_salt() -> bytes:
        return os.urandom(settings.SALT_LENGTH)

    @staticmethod
    def hash_password(password) -> str: # str -> str:str
        salt = PasswordHash.generate_salt()
        password = password.encode('utf-8')
        hashed = pbkdf2_hmac(settings.HASH_ALGORITHM, password, salt, 600_000 )
        return f"{salt.hex()}:{hashed.hex()}"

    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        salt_hash, pass_hash = hashed_password.split(settings.HASH_SEPARATOR)
        salt = bytes.fromhex(salt_hash)
        password = password.encode('utf-8')
        password = pbkdf2_hmac(settings.HASH_ALGORITHM, password, salt, 600_000).hex()
        return password == pass_hash