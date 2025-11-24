from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectRead
from app.crud import project as crud_project
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post(
    "/",
    response_model=ProjectRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_project.create_project(db=db, project=project, current_user=current_user)


@router.get(
    "/",
    response_model=List[ProjectRead],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def list_projects(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    start: int = 0,
    limit: int = 10,
):
    return crud_project.get_projects(db=db, current_user=current_user, start=start, limit=limit)


@router.get(
    "/{project_id}",
    response_model=ProjectRead,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_project = crud_project.get_project(db=db, project_id=project_id)
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")

    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "staff":
        assigned = (
            db.query(models.ProjectAllocation)
            .filter(
                models.ProjectAllocation.project_id == project_id,
                models.ProjectAllocation.user_id == current_user.id,
            )
            .first()
        )
        if not assigned:
            raise HTTPException(status_code=403, detail="Access denied")

    elif group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
        if not company or db_project.company_id != company.id:
            raise HTTPException(status_code=403, detail="Access denied")

    return db_project


@router.put(
    "/{project_id}",
    response_model=ProjectRead,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def update_project(
    project_id: int,
    project: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_project.update_project(db=db, project_id=project_id, project=project, current_user=current_user)


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin"]))],
)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_project.delete_project(db=db, project_id=project_id, current_user=current_user)


@router.put(
    "/{project_id}/restore",
    response_model=ProjectRead,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def restore_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_project.restore_project(db=db, project_id=project_id, current_user=current_user)
