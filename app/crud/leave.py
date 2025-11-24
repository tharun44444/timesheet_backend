from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime
from app import models, schemas


def create_leave(db: Session, leave: schemas.LeaveCreate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    user_id = leave.user_id or current_user.id

    # 🧩 Restrict who can create for others
    if leave.user_id and leave.user_id != current_user.id:
        if group_name not in ["admin", "company"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not allowed to apply leave for other users.",
            )

    user = db.query(models.User).filter(models.User.id == user_id, models.User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=400, detail=f"User with ID {user_id} does not exist or is inactive")

    if leave.to_date < leave.from_date:
        raise HTTPException(status_code=400, detail="'to_date' must be after 'from_date'")

    if group_name == "company":
        company = (
            db.query(models.Company)
            .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
            .first()
        )
        if not company:
            raise HTTPException(status_code=403, detail="Company not found or inactive.")

        staff_ids = [
            s.id
            for s in db.query(models.User.id)
            .join(models.CompanyUser)
            .filter(
                models.CompanyUser.company_id == company.id,
                models.CompanyUser.is_active == True,
            )
            .all()
        ]
        if user_id not in staff_ids:
            raise HTTPException(
                status_code=403,
                detail="You cannot apply leave for another company’s staff.",
            )

    db_leave = models.Leave(
        user_id=user_id,
        from_date=leave.from_date,
        to_date=leave.to_date,
        details=leave.details.strip() if leave.details else None,
        status=leave.status or models.LeaveStatusEnum.PENDING,
        created_at=datetime.utcnow(),
    )

    db.add(db_leave)
    db.commit()
    db.refresh(db_leave)
    return db_leave


def get_leaves(db: Session, current_user, start: int = 0, limit: int = 10):
    """Fetch leaves based on user group."""
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    start = max(0, start - 1)
    query = db.query(models.Leave).filter(models.Leave.is_active == True)

    if group_name == "admin":
        return query.offset(start).limit(limit).all()

    elif group_name == "company":
        return (
            query.join(models.User)
            .join(models.CompanyUser)
            .filter(
                models.CompanyUser.company_id.in_(
                    db.query(models.Company.id).filter(
                        models.Company.user_id == current_user.id,
                        models.Company.is_active == True,
                    )
                ),
                models.CompanyUser.is_active == True,
            )
            .offset(start)
            .limit(limit)
            .all()
        )

    return (
        query.filter(models.Leave.user_id == current_user.id)
        .offset(start)
        .limit(limit)
        .all()
    )


def get_leave_by_id(db: Session, leave_id: int):
    db_leave = (
        db.query(models.Leave)
        .filter(models.Leave.id == leave_id, models.Leave.is_active == True)
        .first()
    )
    if not db_leave:
        raise HTTPException(status_code=404, detail="Leave not found or inactive")
    return db_leave


def update_leave(db: Session, leave_id: int, leave: schemas.LeaveUpdate, current_user):
    db_leave = get_leave_by_id(db, leave_id)
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "staff" and db_leave.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You cannot update another user's leave.")

    if group_name == "company":
        company = (
            db.query(models.Company)
            .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
            .first()
        )
        if not company:
            raise HTTPException(status_code=403, detail="Company not found or inactive.")

        staff_ids = [
            s.id
            for s in db.query(models.User.id)
            .join(models.CompanyUser)
            .filter(
                models.CompanyUser.company_id == company.id,
                models.CompanyUser.is_active == True,
            )
            .all()
        ]
        if db_leave.user_id not in staff_ids:
            raise HTTPException(status_code=403, detail="Access denied: not your company’s staff.")

    update_data = leave.dict(exclude_unset=True)
    if "to_date" in update_data and "from_date" in update_data:
        if update_data["to_date"] < update_data["from_date"]:
            raise HTTPException(status_code=400, detail="'to_date' must be after 'from_date'")

    for key, value in update_data.items():
        setattr(db_leave, key, value)

    db.commit()
    db.refresh(db_leave)
    return db_leave


def delete_leave(db: Session, leave_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="Only admin or company users can delete leave records.")

    db_leave = db.query(models.Leave).filter(models.Leave.id == leave_id).first()
    if not db_leave:
        raise HTTPException(status_code=404, detail="Leave not found")

    if group_name == "company":
        company = (
            db.query(models.Company)
            .filter(models.Company.user_id == current_user.id)
            .first()
        )
        staff_ids = [
            s.id
            for s in db.query(models.User.id)
            .join(models.CompanyUser)
            .filter(
                models.CompanyUser.company_id == company.id,
                models.CompanyUser.is_active == True,
            )
            .all()
        ]
        if db_leave.user_id not in staff_ids:
            raise HTTPException(status_code=403, detail="Access denied: not your company’s staff.")

    db_leave.is_active = False
    db.commit()
    return {"message": f"🗑️ Leave with ID {leave_id} soft deleted successfully."}


def restore_leave(db: Session, leave_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="Only admin or company users can restore leave records.")

    db_leave = db.query(models.Leave).filter(models.Leave.id == leave_id).first()
    if not db_leave:
        raise HTTPException(status_code=404, detail="Leave not found")

    if db_leave.is_active:
        raise HTTPException(status_code=400, detail="Leave is already active.")

    db_leave.is_active = True
    db.commit()
    db.refresh(db_leave)
    return db_leave
