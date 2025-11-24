from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud, schemas
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/task-workouts", tags=["Task Workouts"])


@router.post(
    "/",
    response_model=schemas.TaskWorkOutResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def create_task_workout(
    workout: schemas.TaskWorkOutCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.task_workout.create_task_workout(db=db, workout=workout, current_user=current_user)


@router.get(
    "/",
    response_model=List[schemas.TaskWorkOutResponse],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def list_task_workouts(
    start: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.task_workout.get_task_workouts(db=db, current_user=current_user, start=start, limit=limit)


@router.get(
    "/{workout_id}",
    response_model=schemas.TaskWorkOutResponse,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_task_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.task_workout.get_task_workout_by_id(db=db, workout_id=workout_id)


@router.put(
    "/{workout_id}",
    response_model=schemas.TaskWorkOutResponse,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def update_task_workout(
    workout_id: int,
    workout: schemas.TaskWorkOutUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.task_workout.update_task_workout(db=db, workout_id=workout_id, workout=workout, current_user=current_user)


@router.delete(
    "/{workout_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def delete_task_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.task_workout.delete_task_workout(db=db, workout_id=workout_id, current_user=current_user)


@router.put(
    "/{workout_id}/restore",
    response_model=schemas.TaskWorkOutResponse,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def restore_task_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.task_workout.restore_task_workout(db=db, workout_id=workout_id, current_user=current_user)
