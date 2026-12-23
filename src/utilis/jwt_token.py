from datetime import datetime, timedelta, timezone
import jwt
from src.utilis.config import settings

def create_access_token(user_id: str):
    expires = datetime.now(timezone.utc) + timedelta(hours=1)
    return jwt.encode({"sub": user_id, "exp": expires}, settings.SECRET_KEY, algorithm="HS256")