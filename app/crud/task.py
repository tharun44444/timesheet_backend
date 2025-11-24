# from sqlalchemy.orm import Session
# from sqlalchemy.exc import IntegrityError
# from fastapi import HTTPException, status
# from datetime import datetime
# from app import models, schemas


# def create_task(db: Session, task: schemas.TaskCreate, current_user):
#     access_name = current_user.access.name.lower() if current_user.access else "staff"

#     if access_name not in ["admin", "company"]:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="Only administrators or company users can create tasks.",
#         )

#     last_task = db.query(models.Task).order_by(models.Task.id.desc()).first()
#     next_number = 1 if not last_task else last_task.id + 1
#     identifier = f"TASK{next_number:03d}"

#     project = None
#     if task.project_id:
#         project = db.query(models.Project).filter(models.Project.id == task.project_id, models.Project.is_active == True).first()
#         if not project:
#             raise HTTPException(status_code=400, detail="Project does not exist or inactive")

#     if access_name == "company" and project:
#         company = db.query(models.Company).filter(models.Company.user_id == current_user.id, models.Company.is_active == True).first()
#         if not company or project.company_id != company.id:
#             raise HTTPException(status_code=403, detail="Cannot assign tasks to another company’s project.")

#     if task.user_id:
#         user = db.query(models.User).filter(models.User.id == task.user_id, models.User.is_active == True).first()
#         if not user:
#             raise HTTPException(status_code=400, detail="Assigned user does not exist or inactive")

#     db_task = models.Task(
#         identifier=identifier,
#         project_id=task.project_id,
#         user_id=task.user_id,
#         title=task.title.strip() if task.title else None,
#         description=task.description,
#         reference_image=task.reference_image,
#         planned_duration_hours=task.planned_duration_hours,
#         planned_duration_minutes=task.planned_duration_minutes,
#         priority=task.priority,
#         progress=models.TaskProgressEnum.PENDING,
#         is_active=True,
#         created_at=datetime.utcnow(),
#     )

#     db.add(db_task)
#     try:
#         db.commit()
#         db.refresh(db_task)
#         return db_task
#     except IntegrityError as e:
#         db.rollback()
#         if "duplicate key" in str(e.orig):
#             raise HTTPException(
#                 status_code=400,
#                 detail=f"Task identifier '{identifier}' already exists. Please retry.",
#             )
#         raise HTTPException(status_code=400, detail=f"Database integrity error: {str(e.orig)}")


# def get_tasks_for_user(db: Session, user: models.User, start: int = 0, limit: int = 10):
#     access_name = user.access.name.lower() if user.access else "staff"
#     start = max(0, start - 1)  

#     query = db.query(models.Task).filter(models.Task.is_active == True)

#     if access_name == "admin":
#         return query.offset(start).limit(limit).all()

#     elif access_name == "company":
#         return (
#             query.join(models.User)
#             .join(models.CompanyUser)
#             .filter(
#                 models.CompanyUser.company_id.in_(
#                     db.query(models.Company.id).filter(models.Company.user_id == user.id, models.Company.is_active == True)
#                 ),
#                 models.CompanyUser.is_active == True
#             )
#             .offset(start)
#             .limit(limit)
#             .all()
#         )

#     return (
#         query.filter(models.Task.user_id == user.id)
#         .offset(start)
#         .limit(limit)
#         .all()
#     )


# def get_task(db: Session, task_id: int):
#     db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found or inactive")

#     consumption = db_task.task_consumption(db)
#     overdue = db_task.overdue_consumption(db)

#     task_data = db_task.__dict__.copy()
#     task_data["consumed_duration"] = f"{consumption['total_hours']} Hrs {consumption['total_minutes']} Mins"
#     task_data["overdue_duration"] = f"{overdue['overdue_hours']} Hrs {overdue['overdue_minutes']} Mins"
#     return task_data


# def update_task(db: Session, task_id: int, task: schemas.TaskUpdate, current_user):
#     db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found or inactive")

#     access_name = current_user.access.name.lower() if current_user.access else "staff"

#     if "progress" in task.dict(exclude_unset=True):
#         if access_name not in ["admin", "company"] and db_task.user_id != current_user.id:
#             raise HTTPException(
#                 status_code=403,
#                 detail="Only admins, company users, or the task creator can update progress."
#             )

#     if access_name == "staff" and db_task.user_id != current_user.id:
#         raise HTTPException(status_code=403, detail="Access denied: cannot update this task.")

#     update_data = task.dict(exclude_unset=True)
#     update_data.pop("identifier", None)

#     for key, value in update_data.items():
#         setattr(db_task, key, value)

#     db.commit()
#     db.refresh(db_task)
#     return db_task


# def delete_task(db: Session, task_id: int, current_user):
#     access_name = current_user.access.name.lower() if current_user.access else "staff"
#     if access_name != "admin":
#         raise HTTPException(status_code=403, detail="Only administrators can delete tasks.")

#     db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found")

#     db_task.is_active = False
#     db.commit()
#     return {"message": f"🗑️ Task with ID {task_id} has been deactivated"}


# def get_task_summary(db: Session, task_id: int):
#     db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found or inactive")

#     consumption = db_task.task_consumption(db)
#     overdue = db_task.overdue_consumption(db)

#     return {
#         "task_id": db_task.id,
#         "title": db_task.title,
#         "planned_duration": f"{db_task.planned_duration_hours or 0} Hrs {db_task.planned_duration_minutes or 0} Mins",
#         "consumed_duration": f"{consumption['total_hours']} Hrs {consumption['total_minutes']} Mins",
#         "overdue_duration": f"{overdue['overdue_hours']} Hrs {overdue['overdue_minutes']} Mins",
#     }


# def update_task_status(db: Session, task_id: int, status_data: schemas.TaskStatusUpdate, current_user):
#     """Update only the progress/status of a task."""
#     db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found or inactive")

#     access_name = current_user.access.name.lower() if current_user.access else "staff"

#     if access_name == "staff" and db_task.user_id != current_user.id:
#         raise HTTPException(status_code=403, detail="Access denied: cannot modify another user's task.")

#     if access_name == "company":
#         company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
#         if not company or (db_task.project and db_task.project.company_id != company.id):
#             raise HTTPException(status_code=403, detail="You can only modify tasks within your company.")

#     allowed_statuses = [
#         models.TaskProgressEnum.PENDING,
#         models.TaskProgressEnum.COMPLETED,
#         models.TaskProgressEnum.REJECTED,
#     ]
#     if status_data.progress not in allowed_statuses:
#         raise HTTPException(
#             status_code=400,
#             detail=f"Invalid progress value. Allowed: {[s.value for s in allowed_statuses]}",
#         )

#     db_task.progress = status_data.progress
#     db.commit()
#     db.refresh(db_task)
#     return db_task


# from sqlalchemy.orm import Session
# from sqlalchemy.exc import IntegrityError
# from fastapi import HTTPException, status
# from datetime import datetime
# from app import models, schemas


# def create_task(db: Session, task: schemas.TaskCreate, current_user):
#     group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

#     last_task = db.query(models.Task).order_by(models.Task.id.desc()).first()
#     next_number = 1 if not last_task else last_task.id + 1
#     identifier = f"TASK{next_number:03d}"

#     project = None
#     if task.project_id:
#         project = (
#             db.query(models.Project)
#             .filter(models.Project.id == task.project_id, models.Project.is_active == True)
#             .first()
#         )
#         if not project:
#             raise HTTPException(status_code=400, detail="Project does not exist or inactive")

#     assigned_user = (
#         db.query(models.User)
#         .filter(models.User.id == (task.user_id or current_user.id), models.User.is_active == True)
#         .first()
#     )
#     if not assigned_user:
#         raise HTTPException(status_code=400, detail="Assigned user not found or inactive")

#     if group_name == "admin":
#         pass

#     elif group_name == "company":
#         company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
#         if not company:
#             raise HTTPException(status_code=403, detail="Company record not found.")
#         if project and project.company_id != company.id:
#             raise HTTPException(status_code=403, detail="You cannot assign tasks to another company’s project.")

#     elif group_name == "staff":
#         company_link = (
#             db.query(models.CompanyUser)
#             .filter(models.CompanyUser.user_id == current_user.id, models.CompanyUser.is_active == True)
#             .first()
#         )
#         if not company_link:
#             raise HTTPException(status_code=403, detail="You are not linked to any company.")

#         same_company_user = (
#             db.query(models.CompanyUser)
#             .filter(
#                 models.CompanyUser.company_id == company_link.company_id,
#                 models.CompanyUser.user_id == assigned_user.id,
#                 models.CompanyUser.is_active == True,
#             )
#             .first()
#         )
#         if not same_company_user:
#             raise HTTPException(status_code=403, detail="You can only assign tasks to users within your company.")
#         if project and project.company_id != company_link.company_id:
#             raise HTTPException(status_code=403, detail="You can only create tasks for your company’s projects.")

#     else:
#         raise HTTPException(status_code=403, detail="Invalid user role.")

#     db_task = models.Task(
#         identifier=identifier,
#         project_id=task.project_id,
#         user_id=assigned_user.id,
#         title=task.title.strip() if task.title else None,
#         description=task.description,
#         reference_image=task.reference_image,
#         planned_duration_hours=task.planned_duration_hours,
#         planned_duration_minutes=task.planned_duration_minutes,
#         priority=task.priority,
#         progress=models.TaskProgressEnum.PENDING,
#         is_active=True,
#         created_at=datetime.utcnow(),
#     )

#     db.add(db_task)
#     try:
#         db.commit()
#         db.refresh(db_task)
#         return db_task
#     except IntegrityError as e:
#         db.rollback()
#         raise HTTPException(status_code=400, detail=f"Database integrity error: {str(e.orig)}")


# def get_tasks_for_user(
#     db: Session,
#     user: models.User,
#     start: int = 0,
#     limit: int = 10,
#     company_id: int | None = None,
#     project_id: int | None = None,
#     progress: str | None = None,
#     username: str | None = None,
# ):
#     group_name = user.user_group.name.lower() if user.user_group else "staff"
#     start = max(0, start - 1)

#     query = db.query(models.Task).filter(models.Task.is_active == True)

#     # Role-based access
#     if group_name == "admin":
#         pass
#     elif group_name == "company":
#         company = (
#             db.query(models.Company)
#             .filter(models.Company.user_id == user.id, models.Company.is_active == True)
#             .first()
#         )
#         if not company:
#             raise HTTPException(status_code=404, detail="No company found for this user.")
#         query = (
#             query.join(models.Project)
#             .filter(models.Project.company_id == company.id)
#         )
#     else:
#         query = query.filter(models.Task.user_id == user.id)

#     # Apply filters
#     if company_id:
#         query = (
#             query.join(models.Project)
#             .filter(models.Project.company_id == company_id)
#         )

#     if project_id:
#         query = query.filter(models.Task.project_id == project_id)

#     if progress:
#         query = query.filter(models.Task.progress == progress.upper())

#     if username:
#         query = (
#             query.join(models.User)
#             .filter(models.User.username.ilike(f"%{username}%"))
#         )

#     return query.offset(start).limit(limit).all()


# def get_task(db: Session, task_id: int):
#     db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found or inactive")

#     consumption = db_task.task_consumption(db)
#     overdue = db_task.overdue_consumption(db)
#     task_data = db_task.__dict__.copy()
#     task_data["consumed_duration"] = f"{consumption['total_hours']} Hrs {consumption['total_minutes']} Mins"
#     task_data["overdue_duration"] = f"{overdue['overdue_hours']} Hrs {overdue['overdue_minutes']} Mins"
#     return task_data


# def update_task(db: Session, task_id: int, task: schemas.TaskUpdate, current_user):
#     db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found or inactive")

#     group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
#     if group_name == "staff" and db_task.user_id != current_user.id:
#         raise HTTPException(status_code=403, detail="Access denied: cannot update this task.")

#     update_data = task.dict(exclude_unset=True)
#     for key, value in update_data.items():
#         setattr(db_task, key, value)

#     db.commit()
#     db.refresh(db_task)
#     return db_task


# def delete_task(db: Session, task_id: int, current_user):
#     group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
#     if group_name != "admin":
#         raise HTTPException(status_code=403, detail="Only administrators can delete tasks.")

#     db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found")

#     db_task.is_active = False
#     db.commit()
#     return {"message": f"🗑️ Task '{db_task.title}' has been deactivated."}


# def get_task_summary(db: Session, task_id: int):
#     db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found or inactive")

#     consumption = db_task.task_consumption(db)
#     overdue = db_task.overdue_consumption(db)
#     return {
#         "task_id": db_task.id,
#         "title": db_task.title,
#         "planned_duration": f"{db_task.planned_duration_hours or 0} Hrs {db_task.planned_duration_minutes or 0} Mins",
#         "consumed_duration": f"{consumption['total_hours']} Hrs {consumption['total_minutes']} Mins",
#         "overdue_duration": f"{overdue['overdue_hours']} Hrs {overdue['overdue_minutes']} Mins",
#     }


# def update_task_status(db: Session, task_id: int, status_data: schemas.TaskStatusUpdate, current_user):
#     db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
#     if not db_task:
#         raise HTTPException(status_code=404, detail="Task not found or inactive")

#     group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

#     if group_name == "staff" and db_task.user_id != current_user.id:
#         raise HTTPException(status_code=403, detail="Access denied: cannot modify another user's task.")
#     if group_name == "company":
#         company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
#         if not company or (db_task.project and db_task.project.company_id != company.id):
#             raise HTTPException(status_code=403, detail="You can only modify tasks within your company.")

#     db_task.progress = status_data.progress
#     db.commit()
#     db.refresh(db_task)
#     return db_task


from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from datetime import datetime
from app import models, schemas


def validate_active_record(db: Session, model, record_id: int, model_name: str):
    if not record_id:
        return None
    record = db.query(model).filter(model.id == record_id, model.is_active == True).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{model_name} with id {record_id} does not exist or is inactive."
        )
    return record


def create_task(db: Session, task: schemas.TaskCreate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    project = None
    if task.project_id:
        project = validate_active_record(db, models.Project, task.project_id, "Project")

    assigned_user_id = task.user_id or current_user.id
    assigned_user = validate_active_record(db, models.User, assigned_user_id, "User")

    if group_name == "company":
        company = db.query(models.Company).filter(
            models.Company.user_id == current_user.id,
            models.Company.is_active == True
        ).first()
        if not company:
            raise HTTPException(status_code=403, detail="Company record not found.")
        if project and project.company_id != company.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot assign tasks to another company's project."
            )

    elif group_name == "staff":
        company_link = db.query(models.CompanyUser).filter(
            models.CompanyUser.user_id == current_user.id,
            models.CompanyUser.is_active == True
        ).first()
        if not company_link:
            raise HTTPException(status_code=403, detail="You are not linked to any company.")

        same_company_user = db.query(models.CompanyUser).filter(
            models.CompanyUser.company_id == company_link.company_id,
            models.CompanyUser.user_id == assigned_user.id,
            models.CompanyUser.is_active == True
        ).first()
        if not same_company_user:
            raise HTTPException(
                status_code=403,
                detail="You can only assign tasks to users within your company."
            )

        if project and project.company_id != company_link.company_id:
            raise HTTPException(
                status_code=403,
                detail="You can only create tasks for your company’s projects."
            )

    elif group_name != "admin":
        raise HTTPException(status_code=403, detail="Invalid user role.")

    last_task = db.query(models.Task).order_by(models.Task.id.desc()).first()
    next_number = 1 if not last_task else last_task.id + 1
    identifier = f"TASK{next_number:03d}"

    db_task = models.Task(
        identifier=identifier,
        project_id=task.project_id,
        user_id=assigned_user.id,
        title=task.title.strip() if task.title else None,
        description=task.description,
        reference_image=task.reference_image,
        planned_duration_hours=task.planned_duration_hours,
        planned_duration_minutes=task.planned_duration_minutes,
        priority=task.priority,
        progress=models.TaskProgressEnum.PENDING,
        is_active=True,
        created_at=datetime.utcnow(),
    )

    db.add(db_task)
    try:
        db.commit()
        db.refresh(db_task)
        return db_task
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Database integrity error: {str(e.orig)}")


def get_tasks_for_user(
    db: Session,
    user: models.User,
    start: int = 0,
    limit: int = 10,
    company_id: int | None = None,
    project_id: int | None = None,
    progress: str | None = None,
    username: str | None = None,
):
    group_name = user.user_group.name.lower() if user.user_group else "staff"
    start = max(0, start - 1)

    query = db.query(models.Task).filter(models.Task.is_active == True)

    if group_name == "admin":
        pass
    elif group_name == "company":
        company = db.query(models.Company).filter(
            models.Company.user_id == user.id,
            models.Company.is_active == True
        ).first()
        if not company:
            raise HTTPException(status_code=404, detail="No company found for this user.")
        query = query.join(models.Project).filter(models.Project.company_id == company.id)
    else:
        query = query.filter(models.Task.user_id == user.id)

    if company_id:
        query = query.join(models.Project).filter(models.Project.company_id == company_id)
    if project_id:
        query = query.filter(models.Task.project_id == project_id)
    if progress:
        query = query.filter(models.Task.progress == progress.upper())
    if username:
        query = query.join(models.User).filter(models.User.username.ilike(f"%{username}%"))

    return query.offset(start).limit(limit).all()


def get_task(db: Session, task_id: int):
    db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found or inactive")

    consumption = db_task.task_consumption(db)
    overdue = db_task.overdue_consumption(db)
    task_data = db_task.__dict__.copy()
    task_data["consumed_duration"] = f"{consumption['total_hours']} Hrs {consumption['total_minutes']} Mins"
    task_data["overdue_duration"] = f"{overdue['overdue_hours']} Hrs {overdue['overdue_minutes']} Mins"
    return task_data


def update_task(db: Session, task_id: int, task: schemas.TaskUpdate, current_user):
    db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found or inactive")

    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    if group_name == "staff" and db_task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied: cannot update this task.")

    update_data = task.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)

    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    if group_name != "admin":
        raise HTTPException(status_code=403, detail="Only administrators can delete tasks.")

    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db_task.is_active = False
    db.commit()
    return {"message": f"🗑️ Task '{db_task.title}' has been deactivated."}


def get_task_summary(db: Session, task_id: int):
    db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found or inactive")

    consumption = db_task.task_consumption(db)
    overdue = db_task.overdue_consumption(db)
    return {
        "task_id": db_task.id,
        "title": db_task.title,
        "planned_duration": f"{db_task.planned_duration_hours or 0} Hrs {db_task.planned_duration_minutes or 0} Mins",
        "consumed_duration": f"{consumption['total_hours']} Hrs {consumption['total_minutes']} Mins",
        "overdue_duration": f"{overdue['overdue_hours']} Hrs {overdue['overdue_minutes']} Mins",
    }


def update_task_status(db: Session, task_id: int, status_data: schemas.TaskStatusUpdate, current_user):
    db_task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.is_active == True).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found or inactive")

    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "staff" and db_task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied: cannot modify another user's task.")
    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id).first()
        if not company or (db_task.project and db_task.project.company_id != company.id):
            raise HTTPException(status_code=403, detail="You can only modify tasks within your company.")

    db_task.progress = status_data.progress
    db.commit()
    db.refresh(db_task)
    return db_task
