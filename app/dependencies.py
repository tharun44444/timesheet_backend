from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import decode_access_token
from app import models, crud

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = crud.user.get_user_by_id(db=db, user_id=int(user_id))
    if not user:
        raise credentials_exception
    return user


def require_group(allowed_groups: list[str]):
    def group_checker(current_user=Depends(get_current_user), db: Session = Depends(get_db)):

        user_group = db.query(models.UserGroup).filter(models.UserGroup.id == current_user.user_group_id).first()
        group_name = user_group.name.lower() if user_group else "staff"

        if group_name not in [g.lower() for g in allowed_groups]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied for group '{group_name}'. Required: {', '.join(allowed_groups)}",
            )
        return current_user

    return group_checker
