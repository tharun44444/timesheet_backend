from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app import schemas, crud
from app.database import get_db
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/leaves", tags=["Leaves"])


@router.post(
    "/",
    response_model=schemas.LeaveResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def create_leave(
    leave: schemas.LeaveCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.leave.create_leave(db=db, leave=leave, current_user=current_user)


@router.get(
    "/",
    response_model=List[schemas.LeaveResponse],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def list_leaves(
    start: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.leave.get_leaves(db=db, current_user=current_user, start=start, limit=limit)


@router.get(
    "/{leave_id}",
    response_model=schemas.LeaveResponse,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.leave.get_leave_by_id(db=db, leave_id=leave_id)


@router.put(
    "/{leave_id}",
    response_model=schemas.LeaveResponse,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def update_leave(
    leave_id: int,
    leave: schemas.LeaveUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.leave.update_leave(db=db, leave_id=leave_id, leave=leave, current_user=current_user)


@router.delete(
    "/{leave_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def delete_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.leave.delete_leave(db=db, leave_id=leave_id, current_user=current_user)


@router.put(
    "/{leave_id}/restore",
    response_model=schemas.LeaveResponse,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def restore_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.leave.restore_leave(db=db, leave_id=leave_id, current_user=current_user)
