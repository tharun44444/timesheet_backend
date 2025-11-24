from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app import models, schemas


def get_project(db: Session, project_id: int):
    return (
        db.query(models.Project)
        .filter(models.Project.id == project_id, models.Project.is_active == True)
        .first()
    )


def get_projects(db: Session, current_user, start: int = 0, limit: int = 10):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    start = max(0, start - 1)

    query = db.query(models.Project).filter(models.Project.is_active == True)

    if group_name == "admin":
        return query.offset(start).limit(limit).all()

    elif group_name == "company":
        company = (
            db.query(models.Company)
            .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
            .first()
        )
        if not company:
            raise HTTPException(status_code=404, detail="No company found for this user.")
        return (
            query.filter(models.Project.company_id == company.id)
            .offset(start)
            .limit(limit)
            .all()
        )

    return (
        query.join(models.ProjectAllocation)
        .filter(models.ProjectAllocation.user_id == current_user.id)
        .offset(start)
        .limit(limit)
        .all()
    )


def create_project(db: Session, project: schemas.ProjectCreate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None

    if group_name not in ["admin", "company"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators or company users can create projects.",
        )

    company_id = None
    if group_name == "admin":
        if not project.company_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Admin must specify a company_id when creating a project.",
            )
        company_id = project.company_id
    elif group_name == "company":
        company = (
            db.query(models.Company)
            .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
            .first()
        )
        if not company:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No company found for the current user.",
            )
        company_id = company.id

    existing_project = (
        db.query(models.Project)
        .filter(
            models.Project.company_id == company_id,
            models.Project.name.ilike(project.name.strip()),
            models.Project.is_active == True,
        )
        .first()
    )
    if existing_project:
        raise HTTPException(
            status_code=400,
            detail=f"A project named '{project.name}' already exists for this company.",
        )

    db_project = models.Project(
        name=project.name.strip(),
        company_id=company_id,
    )

    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


def update_project(db: Session, project_id: int, project: schemas.ProjectUpdate, current_user):
    db_project = get_project(db, project_id)
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")

    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="Access denied.")

    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
        if not company or db_project.company_id != company.id:
            raise HTTPException(status_code=403, detail="You cannot update other companies’ projects.")

    update_data = project.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_project, key, value)

    db.commit()
    db.refresh(db_project)
    return db_project


def delete_project(db: Session, project_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can delete projects.",
        )

    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")

    db_project.is_active = False
    db.commit()
    return {"message": f"🗑️ Project '{db_project.name}' soft deleted successfully"}


def restore_project(db: Session, project_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else None
    if group_name not in ["admin", "company"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators or company users can restore projects.",
        )

    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")

    if db_project.is_active:
        raise HTTPException(status_code=400, detail="Project is already active.")

    db_project.is_active = True
    db.commit()
    db.refresh(db_project)
    return db_project
