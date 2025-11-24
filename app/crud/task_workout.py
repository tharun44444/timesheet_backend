from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime
from app import models, schemas


def create_task_workout(db: Session, workout: schemas.TaskWorkOutCreate, current_user):
    task = db.query(models.Task).filter(models.Task.id == workout.task_id, models.Task.is_active == True).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Task with ID {workout.task_id} does not exist or is inactive.",
        )

    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "staff" and task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only log workouts for your own tasks.")

    if group_name == "company":
        company = (
            db.query(models.Company)
            .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
            .first()
        )
        if not company:
            raise HTTPException(status_code=403, detail="Company record not found.")

        staff_ids = (
            db.query(models.User.id)
            .join(models.CompanyUser)
            .filter(models.CompanyUser.company_id == company.id, models.CompanyUser.is_active == True)
            .all()
        )
        staff_ids = [s.id for s in staff_ids]
        if task.user_id not in staff_ids:
            raise HTTPException(status_code=403, detail="You can only log workouts for your company’s staff.")

    db_workout = models.TaskWorkOut(
        task_id=workout.task_id,
        checkin=workout.checkin,
        checkout=workout.checkout,
        details_of_work=workout.details_of_work.strip() if workout.details_of_work else None,
        created_at=datetime.utcnow(),
    )

    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    return db_workout


def get_task_workouts(db: Session, current_user, start: int = 0, limit: int = 10):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    start = max(0, start - 1)

    query = db.query(models.TaskWorkOut).filter(models.TaskWorkOut.is_active == True)

    if group_name == "admin":
        return query.offset(start).limit(limit).all()

    if group_name == "company":
        return (
            query.join(models.Task)
            .join(models.User)
            .join(models.CompanyUser)
            .filter(
                models.CompanyUser.company_id.in_(
                    db.query(models.Company.id)
                    .filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
                ),
                models.CompanyUser.is_active == True
            )
            .offset(start)
            .limit(limit)
            .all()
        )

    return (
        query.join(models.Task)
        .filter(models.Task.user_id == current_user.id)
        .offset(start)
        .limit(limit)
        .all()
    )


def get_task_workout_by_id(db: Session, workout_id: int):
    db_workout = db.query(models.TaskWorkOut).filter(
        models.TaskWorkOut.id == workout_id,
        models.TaskWorkOut.is_active == True
    ).first()
    if not db_workout:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task workout not found or inactive.")
    return db_workout


def update_task_workout(db: Session, workout_id: int, workout: schemas.TaskWorkOutUpdate, current_user):
    db_workout = get_task_workout_by_id(db, workout_id)
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "staff" and db_workout.task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied: cannot edit this workout.")

    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id, models.Company.is_active == True).first()
        staff_ids = (
            db.query(models.User.id)
            .join(models.CompanyUser)
            .filter(models.CompanyUser.company_id == company.id, models.CompanyUser.is_active == True)
            .all()
        )
        staff_ids = [s.id for s in staff_ids]
        if db_workout.task.user_id not in staff_ids:
            raise HTTPException(status_code=403, detail="Access denied: not your company’s workout.")

    update_data = workout.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_workout, key, value)

    db.commit()
    db.refresh(db_workout)
    return db_workout


def delete_task_workout(db: Session, workout_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="Only admins or company users can delete workouts.")

    db_workout = db.query(models.TaskWorkOut).filter(models.TaskWorkOut.id == workout_id).first()
    if not db_workout:
        raise HTTPException(status_code=404, detail="Task workout not found.")

    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
        staff_ids = (
            db.query(models.User.id)
            .join(models.CompanyUser)
            .filter(models.CompanyUser.company_id == company.id, models.CompanyUser.is_active == True)
            .all()
        )
        staff_ids = [s.id for s in staff_ids]
        if db_workout.task.user_id not in staff_ids:
            raise HTTPException(status_code=403, detail="Cannot delete workouts outside your company.")

    db_workout.is_active = False
    db.commit()
    return {"message": f"🗑️ Task workout with ID {workout_id} soft deleted successfully."}


def restore_task_workout(db: Session, workout_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="Only admins or company users can restore workouts.")

    db_workout = db.query(models.TaskWorkOut).filter(models.TaskWorkOut.id == workout_id).first()
    if not db_workout:
        raise HTTPException(status_code=404, detail="Task workout not found.")

    if db_workout.is_active:
        raise HTTPException(status_code=400, detail="Workout is already active.")

    db_workout.is_active = True
    db.commit()
    db.refresh(db_workout)
    return db_workout
