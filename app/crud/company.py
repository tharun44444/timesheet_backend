from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from datetime import datetime
from app import models, schemas


# def create_company(db: Session, company: schemas.CompanyCreate, current_user):
#     group_name = current_user.user_group.name.lower() if current_user.user_group else None

#     if group_name not in ["admin", "company"]:
#         raise HTTPException(
#             status_code=403,
#             detail="You do not have permission to create a company."
#         )

#     target_user_id = current_user.id

#     existing_company = (
#         db.query(models.Company)
#         .filter(
#             func.lower(models.Company.name) == func.lower(company.name.strip()),
#             models.Company.user_id == target_user_id,
#             models.Company.is_active == True,
#         )
#         .first()
#     )
#     if existing_company:
#         raise HTTPException(
#             status_code=400,
#             detail=f"Company '{company.name}' already exists for this user.",
#         )

#     db_company = models.Company(
#         name=company.name.strip(),
#         user_id=target_user_id,
#         created_at=datetime.utcnow(),
#     )

#     db.add(db_company)
#     db.commit()
#     db.refresh(db_company)
#     return db_company


def create_company(db: Session, company: schemas.CompanyCreate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None

    if group_name not in ["admin", "company"]:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to create a company."
        )

    target_user_id = current_user.id
    clean_name = company.name.strip()

    existing_active = (
        db.query(models.Company)
        .filter(
            func.lower(models.Company.name) == func.lower(clean_name),
            models.Company.user_id == target_user_id,
            models.Company.is_active == True,
        )
        .first()
    )

    if existing_active:
        raise HTTPException(
            status_code=400,
            detail=f"Company '{clean_name}' already exists for this user."
        )

    existing_deleted = (
        db.query(models.Company)
        .filter(
            func.lower(models.Company.name) == func.lower(clean_name),
            models.Company.user_id == target_user_id,
            models.Company.is_active == False,
        )
        .first()
    )

    if existing_deleted:
        existing_deleted.is_active = True
        existing_deleted.created_at = datetime.utcnow() 

        db.commit()
        db.refresh(existing_deleted)
        return existing_deleted

    db_company = models.Company(
        name=clean_name,
        user_id=target_user_id,
        created_at=datetime.utcnow(),
        is_active=True
    )

    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company



def get_companies(db: Session, current_user, start: int = 0, limit: int = 10):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    start = max(0, start - 1)

    query = db.query(models.Company).filter(models.Company.is_active == True)

    if group_name == "admin":
        return query.offset(start).limit(limit).all()

    elif group_name == "company":
        return (
            query.filter(models.Company.user_id == current_user.id)
            .offset(start)
            .limit(limit)
            .all()
        )

    else:
        company = get_company_by_user(db, user_id=current_user.id)
        return [company] if company and company.is_active else []


def get_company(db: Session, company_id: int, current_user):
    db_company = (
        db.query(models.Company)
        .filter(models.Company.id == company_id, models.Company.is_active == True)
        .first()
    )
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")

    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "admin" or db_company.user_id == current_user.id:
        return db_company

    assigned = (
        db.query(models.CompanyUser)
        .filter(
            models.CompanyUser.user_id == current_user.id,
            models.CompanyUser.company_id == company_id,
        )
        .first()
    )
    if not assigned:
        raise HTTPException(status_code=403, detail="Access denied")

    return db_company


def update_company(db: Session, company_id: int, company_update: schemas.CompanyUpdate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name != "admin":
        raise HTTPException(status_code=403, detail="Only administrators can update company details.")

    db_company = (
        db.query(models.Company)
        .filter(models.Company.id == company_id, models.Company.is_active == True)
        .first()
    )
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")

    if company_update.name:
        existing_company = (
            db.query(models.Company)
            .filter(
                func.lower(models.Company.name) == func.lower(company_update.name.strip()),
                models.Company.user_id == db_company.user_id,
                models.Company.id != company_id,
                models.Company.is_active == True,
            )
            .first()
        )
        if existing_company:
            raise HTTPException(
                status_code=400,
                detail=f"Company '{company_update.name}' already exists."
            )

    update_data = company_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_company, key, value)

    db.commit()
    db.refresh(db_company)
    return db_company


def delete_company(db: Session, company_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name != "admin":
        raise HTTPException(status_code=403, detail="Only administrators can delete companies.")

    db_company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")

    db_company.is_active = False
    db.commit()
    return {"message": f"🗑️ Company '{db_company.name}' soft deleted successfully"}


def restore_company(db: Session, company_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="You do not have permission to restore a company.")

    db_company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")

    if db_company.is_active:
        raise HTTPException(status_code=400, detail="Company is already active.")

    db_company.is_active = True
    db.commit()
    db.refresh(db_company)
    return db_company


def get_company_by_user(db: Session, user_id: int):
    return (
        db.query(models.Company)
        .filter(models.Company.user_id == user_id, models.Company.is_active == True)
        .first()
    )


def get_companies_for_company_user(db: Session, company_user_id: int):
    return (
        db.query(models.Company)
        .join(models.CompanyUser)
        .filter(models.CompanyUser.user_id == company_user_id, models.Company.is_active == True)
        .all()
    )
