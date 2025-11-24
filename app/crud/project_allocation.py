from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app import models, schemas


def create_project_allocation(db: Session, allocation: schemas.ProjectAllocationCreate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name not in ["admin", "company"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators or company users can assign staff to projects.",
        )

    user = db.query(models.User).filter(models.User.id == allocation.user_id, models.User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=400, detail=f"User with ID {allocation.user_id} does not exist or is inactive")

    project = (
        db.query(models.Project)
        .filter(models.Project.id == allocation.project_id, models.Project.is_active == True)
        .first()
    )
    if not project:
        raise HTTPException(status_code=400, detail=f"Project with ID {allocation.project_id} does not exist or is inactive")

    if group_name == "company":
        company = (
            db.query(models.Company)
            .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
            .first()
        )
        if not company or project.company_id != company.id:
            raise HTTPException(status_code=403, detail="Cannot assign users to another company's project")

    existing = (
        db.query(models.ProjectAllocation)
        .filter(
            models.ProjectAllocation.user_id == allocation.user_id,
            models.ProjectAllocation.project_id == allocation.project_id,
            models.ProjectAllocation.is_active == True,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="This user is already assigned to the selected project.")

    db_allocation = models.ProjectAllocation(
        project_id=allocation.project_id,
        user_id=allocation.user_id,
        start_date=allocation.start_date,
        end_date=allocation.end_date,
        created_at=datetime.utcnow(),
    )

    db.add(db_allocation)
    db.commit()
    db.refresh(db_allocation)
    return db_allocation


def get_project_allocations(db: Session, current_user, start: int = 0, limit: int = 10):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    start = max(0, start - 1)

    query = db.query(models.ProjectAllocation).filter(models.ProjectAllocation.is_active == True)

    if group_name == "admin":
        return query.offset(start).limit(limit).all()

    elif group_name == "company":
        return (
            query.join(models.Project)
            .join(models.Company)
            .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
            .offset(start)
            .limit(limit)
            .all()
        )

    return (
        query.filter(models.ProjectAllocation.user_id == current_user.id)
        .offset(start)
        .limit(limit)
        .all()
    )


def get_project_allocation_by_id(db: Session, allocation_id: int):
    return (
        db.query(models.ProjectAllocation)
        .filter(models.ProjectAllocation.id == allocation_id, models.ProjectAllocation.is_active == True)
        .first()
    )


def update_project_allocation(db: Session, allocation_id: int, allocation: schemas.ProjectAllocationUpdate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="Only administrators or company users can update allocations.")

    db_allocation = get_project_allocation_by_id(db, allocation_id)
    if not db_allocation:
        raise HTTPException(status_code=404, detail="Project allocation not found")

    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
        if not company:
            raise HTTPException(status_code=403, detail="No company associated with your account.")
        project = db.query(models.Project).filter(models.Project.id == db_allocation.project_id).first()
        if not project or project.company_id != company.id:
            raise HTTPException(status_code=403, detail="You cannot modify another company’s project allocations.")

    update_data = allocation.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_allocation, key, value)

    db.commit()
    db.refresh(db_allocation)
    return db_allocation


def delete_project_allocation(db: Session, allocation_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name != "admin":
        raise HTTPException(status_code=403, detail="Only administrators can delete allocations.")

    db_allocation = db.query(models.ProjectAllocation).filter(models.ProjectAllocation.id == allocation_id).first()
    if not db_allocation:
        raise HTTPException(status_code=404, detail="Project allocation not found")

    db_allocation.is_active = False
    db.commit()
    return {"message": f"🗑️ Project allocation ID {allocation_id} soft deleted successfully."}


def restore_project_allocation(db: Session, allocation_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="Only administrators or company users can restore allocations.")

    db_allocation = db.query(models.ProjectAllocation).filter(models.ProjectAllocation.id == allocation_id).first()
    if not db_allocation:
        raise HTTPException(status_code=404, detail="Project allocation not found")

    if db_allocation.is_active:
        raise HTTPException(status_code=400, detail="Allocation is already active.")

    db_allocation.is_active = True
    db.commit()
    db.refresh(db_allocation)
    return db_allocation
