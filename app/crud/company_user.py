from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app import models, schemas
# from app.models.user_groups import UserGroup



def create_company_user(db: Session, company_user: schemas.CompanyUserCreate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name not in ["admin", "company"]:
        raise HTTPException(
            status_code=403,
            detail="Only administrators or company users can assign staff to companies.",
        )

    company = (
        db.query(models.Company)
        .filter(models.Company.id == company_user.company_id, models.Company.is_active == True)
        .first()
    )
    if not company:
        raise HTTPException(status_code=400, detail="Invalid or inactive company_id")

    user = (
        db.query(models.User)
        .filter(models.User.id == company_user.user_id, models.User.is_active == True)
        .first()
    )
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or inactive user_id")

    existing = (
        db.query(models.CompanyUser)
        .filter(
            models.CompanyUser.company_id == company_user.company_id,
            models.CompanyUser.user_id == company_user.user_id,
            models.CompanyUser.is_active == True,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="User already assigned to this company.")

    db_company_user = models.CompanyUser(
        company_id=company_user.company_id,
        user_id=company_user.user_id,
    )

    db.add(db_company_user)
    db.commit()
    db.refresh(db_company_user)
    return db_company_user


def get_company_users(db: Session, current_user, start: int = 0, limit: int = 10):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    start = max(0, start - 1)

    query = db.query(models.CompanyUser).filter(models.CompanyUser.is_active == True)

    if group_name == "admin":
        return query.offset(start).limit(limit).all()

    elif group_name == "company":
        return (
            query.join(models.Company)
            .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
            .offset(start)
            .limit(limit)
            .all()
        )

    else:
        return (
            query.filter(models.CompanyUser.user_id == current_user.id)
            .offset(start)
            .limit(limit)
            .all()
        )


def get_company_user(db: Session, company_user_id: int, current_user):
    db_company_user = (
        db.query(models.CompanyUser)
        .filter(models.CompanyUser.id == company_user_id, models.CompanyUser.is_active == True)
        .first()
    )
    if not db_company_user:
        raise HTTPException(status_code=404, detail="CompanyUser not found or inactive")

    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "admin":
        return db_company_user

    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
        if company and db_company_user.company_id == company.id:
            return db_company_user
        raise HTTPException(status_code=403, detail="Access denied")

    if db_company_user.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return db_company_user


def update_company_user(db: Session, company_user_id: int, company_user: schemas.CompanyUserUpdate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name not in ["admin", "company"]:
        raise HTTPException(
            status_code=403,
            detail="Only administrators or company users can update company-user assignments.",
        )

    db_company_user = db.query(models.CompanyUser).filter(models.CompanyUser.id == company_user_id).first()
    if not db_company_user:
        raise HTTPException(status_code=404, detail="CompanyUser not found")

    update_data = company_user.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_company_user, key, value)

    db.commit()
    db.refresh(db_company_user)
    return db_company_user


def delete_company_user(db: Session, company_user_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name != "admin":
        raise HTTPException(status_code=403, detail="Only administrators can delete company-user links.")

    db_company_user = db.query(models.CompanyUser).filter(models.CompanyUser.id == company_user_id).first()
    if not db_company_user:
        raise HTTPException(status_code=404, detail="CompanyUser not found")

    db_company_user.is_active = False
    db.commit()
    return {"message": f"🗑️ CompanyUser with ID {company_user_id} soft deleted successfully."}


def restore_company_user(db: Session, company_user_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name not in ["admin", "company"]:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to restore this company-user link.",
        )

    db_company_user = db.query(models.CompanyUser).filter(models.CompanyUser.id == company_user_id).first()
    if not db_company_user:
        raise HTTPException(status_code=404, detail="CompanyUser not found")

    if db_company_user.is_active:
        raise HTTPException(status_code=400, detail="CompanyUser link is already active.")

    db_company_user.is_active = True
    db.commit()
    db.refresh(db_company_user)
    return db_company_user


def get_company_users_by_company_id(db: Session, company_id: int):
    company = (
        db.query(models.Company)
        .filter(models.Company.id == company_id, models.Company.is_active == True)
        .first()
    )
    if not company:
        raise HTTPException(status_code=404, detail="Company not found or inactive")

    return (
        db.query(models.CompanyUser)
        .filter(models.CompanyUser.company_id == company_id, models.CompanyUser.is_active == True)
        .all()
    )
