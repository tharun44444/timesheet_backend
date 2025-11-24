from datetime import datetime, timedelta
from typing import Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.core.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    if not password:
        raise ValueError("Password cannot be empty.")
    password = password[:72]  
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# def create_access_token(user, access_name: Optional[str] = None, expires_delta: Optional[timedelta] = None) -> str:
#     expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))

#     payload = {
#         "sub": str(user.id),
#         "email": user.email,
#         "access_id": getattr(user, "access_id", None),
#         "access_name": access_name or getattr(user.access, "name", "staff"),
#         "exp": expire,
#     }

#     return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
def create_access_token(user, group_name: Optional[str] = None, expires_delta: Optional[timedelta] = None) -> str:
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))

    group_name = group_name or getattr(user.user_group, "name", "staff")
    group_id = getattr(user, "user_group_id", None)

    payload = {
        "sub": str(user.id),
        "email": user.email,
        "group_id": group_id,
        "group_name": group_name,
        "exp": expire,
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)



def decode_access_token(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as e:
        raise ValueError(f"Invalid or expired token: {str(e)}")
