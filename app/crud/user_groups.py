from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from app import models, schemas
from datetime import datetime as dt


def create_user_group(db: Session, group: schemas.UserGroupCreate):
    name_value = group.name.strip().upper()

    existing = (
        db.query(models.UserGroup)
        .filter(func.upper(models.UserGroup.name) == name_value)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User group '{name_value}' already exists.",
        )

    db_group = models.UserGroup(
        name=name_value,
        created_at=dt.utcnow(),
    )
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group


def get_user_groups(db: Session, start: int = 0, limit: int = 100):
    start = max(0, start - 1)
    return db.query(models.UserGroup).filter(models.UserGroup.is_active == True).offset(start).limit(limit).all()


def get_user_group_by_id(db: Session, group_id: int):
    db_group = db.query(models.UserGroup).filter(models.UserGroup.id == group_id, models.UserGroup.is_active == True).first()
    if not db_group:
        raise HTTPException(status_code=404, detail="User group not found or inactive")
    return db_group


def update_user_group(db: Session, group_id: int, group_update: schemas.UserGroupUpdate):
    db_group = db.query(models.UserGroup).filter(models.UserGroup.id == group_id, models.UserGroup.is_active == True).first()
    if not db_group:
        raise HTTPException(status_code=404, detail="User group not found")

    update_data = group_update.dict(exclude_unset=True)
    if "name" in update_data and update_data["name"]:
        update_data["name"] = update_data["name"].strip().upper()
        existing = (
            db.query(models.UserGroups)
            .filter(func.upper(models.UserGroup.name) == update_data["name"], models.UserGroup.id != group_id)
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"User group '{update_data['name']}' already exists.",
            )

    for key, value in update_data.items():
        setattr(db_group, key, value)

    db.commit()
    db.refresh(db_group)
    return db_group


def delete_user_group(db: Session, group_id: int):
    db_group = db.query(models.UserGroup).filter(models.UserGroup.id == group_id).first()
    if not db_group:
        raise HTTPException(status_code=404, detail="User group not found")

    db_group.is_active = False
    db.commit()
    return {"message": f"🗑️ User group with ID {group_id} soft deleted successfully."}


def restore_user_group(db: Session, group_id: int):
    db_group = db.query(models.UserGroup).filter(models.UserGroup.id == group_id).first()
    if not db_group:
        raise HTTPException(status_code=404, detail="User group not found")

    if db_group.is_active:
        raise HTTPException(status_code=400, detail="User group is already active.")

    db_group.is_active = True
    db.commit()
    db.refresh(db_group)
    return db_group
