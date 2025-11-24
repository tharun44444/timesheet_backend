from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas
from app.crud import project_allocation as crud_project_allocation
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/project-allocations", tags=["Project Allocations"])


@router.post(
    "/",
    response_model=schemas.ProjectAllocationResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def create_project_allocation(
    allocation: schemas.ProjectAllocationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_project_allocation.create_project_allocation(db=db, allocation=allocation, current_user=current_user)


@router.get(
    "/",
    response_model=List[schemas.ProjectAllocationResponse],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def list_project_allocations(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    start: int = 0,
    limit: int = 10,
):
    return crud_project_allocation.get_project_allocations(db=db, current_user=current_user, start=start, limit=limit)


@router.get(
    "/{allocation_id}",
    response_model=schemas.ProjectAllocationResponse,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_project_allocation(
    allocation_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_allocation = crud_project_allocation.get_project_allocation_by_id(db=db, allocation_id=allocation_id)
    if not db_allocation:
        raise HTTPException(status_code=404, detail="Project allocation not found")

    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "staff" and db_allocation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
        project = db.query(models.Project).filter(models.Project.id == db_allocation.project_id).first()
        if not company or not project or project.company_id != company.id:
            raise HTTPException(status_code=403, detail="Access denied: not your company’s project allocation")

    return db_allocation


@router.put(
    "/{allocation_id}",
    response_model=schemas.ProjectAllocationResponse,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def update_project_allocation(
    allocation_id: int,
    allocation: schemas.ProjectAllocationUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_project_allocation.update_project_allocation(
        db=db, allocation_id=allocation_id, allocation=allocation, current_user=current_user
    )


@router.delete(
    "/{allocation_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin"]))],
)
def delete_project_allocation(
    allocation_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_project_allocation.delete_project_allocation(db=db, allocation_id=allocation_id, current_user=current_user)


@router.put(
    "/{allocation_id}/restore",
    response_model=schemas.ProjectAllocationResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def restore_project_allocation(
    allocation_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_project_allocation.restore_project_allocation(db=db, allocation_id=allocation_id, current_user=current_user)
