from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from datetime import datetime
from app import models, schemas
from app.core.security import hash_password, verify_password


def create_user(db: Session, user: schemas.UserCreate):
    group_name = (user.user_group_name or "staff").lower()

    group = (
        db.query(models.UserGroup)
        .filter(func.lower(models.UserGroup.name) == group_name)
        .first()
    )
    if not group:
        raise HTTPException(status_code=400, detail=f"User group '{group_name}' not found.")

    deleted_user = (
        db.query(models.User)
        .filter(
            ((models.User.email == user.email) |
             (models.User.username == user.username)),
            models.User.is_active == False
        )
        .first()
    )

    if deleted_user:
        deleted_user.is_active = True
        deleted_user.first_name = user.first_name
        deleted_user.last_name = user.last_name
        deleted_user.email = user.email
        deleted_user.hashed_password = hash_password(user.password)
        deleted_user.user_group_id = group.id
        deleted_user.date_joined = datetime.utcnow()

        db.commit()
        db.refresh(deleted_user)
        return deleted_user

    existing_user = (
        db.query(models.User)
        .filter(
            ((models.User.email == user.email) |
             (models.User.username == user.username)),
            models.User.is_active == True
        )
        .first()
    )

    if existing_user:
        raise HTTPException(status_code=400, detail="Username or Email already exists.")

    hashed_password = hash_password(user.password)

    db_user = models.User(
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        hashed_password=hashed_password,
        user_group_id=group.id,
        date_joined=datetime.utcnow(),
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


def get_users(db: Session, current_user, start: int = 0, limit: int = 10):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    start = max(0, start - 1)

    query = db.query(models.User).filter(models.User.is_active == True)

    if group_name == "admin":
        users_query = query

    elif group_name == "company":
        users_query = (
            query.join(models.CompanyUser)
            .filter(
                models.CompanyUser.company_id.in_(
                    db.query(models.Company.id)
                    .filter(models.Company.user_id == current_user.id)
                ),
                models.CompanyUser.is_active == True
            )
        )

    else:  # staff
        users_query = query.filter(models.User.id == current_user.id)

    return users_query.offset(start).limit(limit).all()


def get_user_by_id(db: Session, user_id: int):
    db_user = (
        db.query(models.User)
        .filter(models.User.id == user_id, models.User.is_active == True)
        .first()
    )

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found or inactive")

    return db_user


def update_user(db: Session, user_id: int, user: schemas.UserUpdate):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = user.dict(exclude_unset=True)

    # ✔ Handle Password Update
    if "password" in update_data and update_data["password"]:
        update_data["hashed_password"] = hash_password(update_data.pop("password"))

    # ✔ Handle User Group Update
    if "user_group_name" in update_data and update_data["user_group_name"]:
        group_name = update_data["user_group_name"].lower()

        group = (
            db.query(models.UserGroup)
            .filter(func.lower(models.UserGroup.name) == group_name)
            .first()
        )

        if not group:
            raise HTTPException(status_code=400, detail=f"User group '{group_name}' not found.")

        update_data["user_group_id"] = group.id
        del update_data["user_group_name"]

    for key, value in update_data.items():
        setattr(db_user, key, value)

    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    db_user.is_active = False
    db.commit()

    return {"message": f"🗑️ User with ID {user_id} soft deleted successfully."}


def restore_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if db_user.is_active:
        raise HTTPException(status_code=400, detail="User is already active.")

    db_user.is_active = True
    db.commit()
    db.refresh(db_user)

    return db_user


def authenticate_user(db: Session, username_or_email: str, password: str):
    user = (
        db.query(models.User)
        .filter(
            ((models.User.email == username_or_email) |
             (models.User.username == username_or_email)),
            models.User.is_active == True
        )
        .first()
    )

    if not user or not verify_password(password, user.hashed_password):
        return None

    return user
