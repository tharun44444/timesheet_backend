from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import user as crud_user
from app.core.security import create_access_token
from app import models

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/token", summary="Login and get JWT access token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = crud_user.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_group = db.query(models.UserGroup).filter(models.UserGroup.id == user.user_group_id).first()
    if not user_group or not user_group.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User group is missing or inactive. Contact an administrator.",
        )

    access_token = create_access_token(user=user)

    return {
        "status": "success",
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "user_group_id": user_group.id,
        "user_group_name": user_group.name,
        "email": user.email,
    }
