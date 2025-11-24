# from sqlalchemy.orm import Session
# from datetime import datetime
# from fastapi import HTTPException, status
# from app import models, schemas


# def create_timesheet(db: Session, timesheet: schemas.TimeSheetCreate, current_user):
#     """Create a new timesheet entry (Admin, Company, or Staff)."""
#     access_name = current_user.access.name.lower() if current_user.access else "staff"

#     # ✅ Only admin/company can create for others
#     if timesheet.user_id and timesheet.user_id != current_user.id:
#         if access_name not in ["admin", "company"]:
#             raise HTTPException(status_code=403, detail="You can only create your own timesheet.")
#     user_id = timesheet.user_id or current_user.id

#     # ✅ Validate project
#     project = None
#     if timesheet.project_id:
#         project = (
#             db.query(models.Project)
#             .filter(models.Project.id == timesheet.project_id, models.Project.is_active == True)
#             .first()
#         )
#         if not project:
#             raise HTTPException(status_code=400, detail="Project does not exist or inactive")

#     # ✅ Validate task
#     task = None
#     if timesheet.task_id:
#         task = (
#             db.query(models.Task)
#             .filter(models.Task.id == timesheet.task_id, models.Task.is_active == True)
#             .first()
#         )
#         if not task:
#             raise HTTPException(status_code=400, detail="Task does not exist or inactive")

#         if timesheet.project_id and task.project_id != timesheet.project_id:
#             raise HTTPException(status_code=400, detail="Task does not belong to the given project")

#     # ✅ Validate company staff if company user
#     if access_name == "company":
#         company = db.query(models.Company).filter(models.Company.user_id == current_user.id, models.Company.is_active == True).first()
#         staff_ids = (
#             db.query(models.User.id)
#             .join(models.CompanyUser)
#             .filter(models.CompanyUser.company_id == company.id, models.CompanyUser.is_active == True)
#             .all()
#         )
#         staff_ids = [s.id for s in staff_ids]
#         if user_id not in staff_ids:
#             raise HTTPException(status_code=403, detail="You cannot create timesheets for another company’s staff.")

#     # ✅ Create record
#     db_ts = models.TimeSheet(
#         project_id=timesheet.project_id,
#         task_id=timesheet.task_id,
#         user_id=user_id,
#         date=timesheet.date,
#         checkin=timesheet.checkin,
#         checkout=timesheet.checkout,
#         details_of_work=timesheet.details_of_work.strip() if timesheet.details_of_work else None,
#         created_at=datetime.utcnow(),
#     )

#     db.add(db_ts)
#     db.commit()
#     db.refresh(db_ts)

#     # Return with formatted response
#     return serialize_timesheet(db_ts)


# def get_timesheets(db: Session, current_user, start: int = 0, limit: int = 10):
#     """Retrieve all active timesheets with formatted fields."""
#     access_name = current_user.access.name.lower() if current_user.access else "staff"
#     start = max(0, start - 1)

#     query = db.query(models.TimeSheet).filter(models.TimeSheet.is_active == True)

#     if access_name == "admin":
#         timesheets = query.offset(start).limit(limit).all()
#     elif access_name == "company":
#         timesheets = (
#             query.join(models.User)
#             .join(models.CompanyUser)
#             .filter(
#                 models.CompanyUser.company_id.in_(
#                     db.query(models.Company.id).filter(models.Company.user_id == current_user.id, models.Company.is_active == True)
#                 ),
#                 models.CompanyUser.is_active == True
#             )
#             .offset(start)
#             .limit(limit)
#             .all()
#         )
#     else:
#         timesheets = (
#             query.filter(models.TimeSheet.user_id == current_user.id)
#             .offset(start)
#             .limit(limit)
#             .all()
#         )

#     return [serialize_timesheet(ts) for ts in timesheets]


# def get_timesheet_by_id(db: Session, timesheet_id: int):
#     """Get a single timesheet by ID with enriched response."""
#     db_ts = (
#         db.query(models.TimeSheet)
#         .filter(models.TimeSheet.id == timesheet_id, models.TimeSheet.is_active == True)
#         .first()
#     )
#     if not db_ts:
#         raise HTTPException(status_code=404, detail="Timesheet not found or inactive")

#     return serialize_timesheet(db_ts)


# def update_timesheet(db: Session, timesheet_id: int, ts_update: schemas.TimeSheetUpdate, current_user):
#     db_ts = (
#         db.query(models.TimeSheet)
#         .filter(models.TimeSheet.id == timesheet_id, models.TimeSheet.is_active == True)
#         .first()
#     )
#     if not db_ts:
#         raise HTTPException(status_code=404, detail="Timesheet not found")

#     access_name = current_user.access.name.lower() if current_user.access else "staff"

#     if access_name == "staff" and db_ts.user_id != current_user.id:
#         raise HTTPException(status_code=403, detail="Access denied: cannot update this timesheet.")

#     if access_name == "company":
#         company = db.query(models.Company).filter(models.Company.user_id == current_user.id, models.Company.is_active == True).first()
#         staff_ids = (
#             db.query(models.User.id)
#             .join(models.CompanyUser)
#             .filter(models.CompanyUser.company_id == company.id, models.CompanyUser.is_active == True)
#             .all()
#         )
#         staff_ids = [s.id for s in staff_ids]
#         if db_ts.user_id not in staff_ids:
#             raise HTTPException(status_code=403, detail="Access denied: not your company’s timesheet.")

#     update_data = ts_update.dict(exclude_unset=True)

#     for key, value in update_data.items():
#         setattr(db_ts, key, value)

#     db.commit()
#     db.refresh(db_ts)
#     return serialize_timesheet(db_ts)


# def delete_timesheet(db: Session, timesheet_id: int, current_user):
#     access_name = current_user.access.name.lower() if current_user.access else "staff"
#     if access_name != "admin":
#         raise HTTPException(status_code=403, detail="Only administrators can delete timesheets.")

#     db_ts = db.query(models.TimeSheet).filter(models.TimeSheet.id == timesheet_id).first()
#     if not db_ts:
#         raise HTTPException(status_code=404, detail="Timesheet not found")

#     db_ts.is_active = False
#     db.commit()
#     return {"message": f"🗑️ Timesheet with ID {timesheet_id} soft deleted successfully."}


# def restore_timesheet(db: Session, timesheet_id: int, current_user):
#     access_name = current_user.access.name.lower() if current_user.access else "staff"

#     if access_name not in ["admin", "company"]:
#         raise HTTPException(status_code=403, detail="Only administrators or company users can restore timesheets.")

#     db_ts = db.query(models.TimeSheet).filter(models.TimeSheet.id == timesheet_id).first()
#     if not db_ts:
#         raise HTTPException(status_code=404, detail="Timesheet not found")

#     if db_ts.is_active:
#         raise HTTPException(status_code=400, detail="Timesheet is already active.")

#     db_ts.is_active = True
#     db.commit()
#     db.refresh(db_ts)
#     return serialize_timesheet(db_ts)


# # 🧠 Helper serializer to enrich response
# def serialize_timesheet(ts: models.TimeSheet):
#     return {
#         # 🏁 Always first six
#         "user_id": ts.user.id if ts.user else None,
#         "username": ts.user.username or f"{(ts.user.first_name or '').strip()} {(ts.user.last_name or '').strip()}".strip() if ts.user else None,
#         "project_id": ts.project.id if ts.project else None,
#         "project_name": ts.project.name if ts.project else None,
#         "task_id": ts.task.id if ts.task else None,
#         "task_title": ts.task.title if ts.task else None,

#         # 🔽 Remaining fields
#         "date": ts.date,
#         "checkin": ts.checkin,
#         "checkout": ts.checkout,
#         "details_of_work": ts.details_of_work,
#         "is_active": ts.is_active,
#         "created_at": ts.created_at,
#     }



from sqlalchemy.orm import Session
from datetime import datetime
from fastapi import HTTPException, status
from app import models, schemas


def create_timesheet(db: Session, timesheet: schemas.TimeSheetCreate, current_user):
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    user = None
    if timesheet.user_id:
        user = db.query(models.User).filter(models.User.id == timesheet.user_id, models.User.is_active == True).first()
    elif timesheet.username:
        user = db.query(models.User).filter(models.User.username == timesheet.username, models.User.is_active == True).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found or inactive.")
    user_id = user.id

    if timesheet.user_id and timesheet.username and user.username != timesheet.username:
        raise HTTPException(status_code=400, detail=f"User ID {timesheet.user_id} does not match username '{timesheet.username}'.")

    project = None
    if timesheet.project_id:
        project = db.query(models.Project).filter(models.Project.id == timesheet.project_id, models.Project.is_active == True).first()
    elif timesheet.project_name:
        project = db.query(models.Project).filter(models.Project.name == timesheet.project_name, models.Project.is_active == True).first()

    project_id = project.id if project else None

    if timesheet.project_id and timesheet.project_name and project and project.name != timesheet.project_name:
        raise HTTPException(status_code=400, detail=f"Project ID {timesheet.project_id} does not match project name '{timesheet.project_name}'.")

    task = None
    if timesheet.task_id:
        task = db.query(models.Task).filter(models.Task.id == timesheet.task_id, models.Task.is_active == True).first()
    elif timesheet.task_title:
        task = db.query(models.Task).filter(models.Task.title == timesheet.task_title, models.Task.is_active == True).first()

    task_id = task.id if task else None

    if timesheet.task_id and timesheet.task_title and task and task.title != timesheet.task_title:
        raise HTTPException(status_code=400, detail=f"Task ID {timesheet.task_id} does not match task title '{timesheet.task_title}'.")

    if task and project and task.project_id != project.id:
        raise HTTPException(status_code=400, detail="Task does not belong to the specified project.")

    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id, models.Company.is_active == True).first()
        if not company:
            raise HTTPException(status_code=403, detail="Company record not found.")

        staff_ids = (
            db.query(models.User.id)
            .join(models.CompanyUser)
            .filter(models.CompanyUser.company_id == company.id, models.CompanyUser.is_active == True)
            .all()
        )
        staff_ids = [s.id for s in staff_ids]
        if user_id not in staff_ids:
            raise HTTPException(status_code=403, detail="You cannot create timesheets for another company’s staff.")

    if group_name == "staff" and user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only create your own timesheet.")

    db_ts = models.TimeSheet(
        user_id=user_id,
        project_id=project_id,
        task_id=task_id,
        date=timesheet.date,
        checkin=timesheet.checkin,
        checkout=timesheet.checkout,
        details_of_work=timesheet.details_of_work.strip() if timesheet.details_of_work else None,
        created_at=datetime.utcnow(),
    )

    db.add(db_ts)
    db.commit()
    db.refresh(db_ts)

    return serialize_timesheet(db_ts)


def get_timesheets(db: Session, current_user, start: int = 0, limit: int = 10):
    """Retrieve all active timesheets with role-based access."""
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    start = max(0, start - 1)
    query = db.query(models.TimeSheet).filter(models.TimeSheet.is_active == True)

    if group_name == "admin":
        timesheets = query.offset(start).limit(limit).all()
    elif group_name == "company":
        timesheets = (
            query.join(models.User)
            .join(models.CompanyUser)
            .filter(
                models.CompanyUser.company_id.in_(
                    db.query(models.Company.id).filter(
                        models.Company.user_id == current_user.id,
                        models.Company.is_active == True
                    )
                ),
                models.CompanyUser.is_active == True
            )
            .offset(start)
            .limit(limit)
            .all()
        )
    else:
        timesheets = (
            query.filter(models.TimeSheet.user_id == current_user.id)
            .offset(start)
            .limit(limit)
            .all()
        )

    return [serialize_timesheet(ts) for ts in timesheets]


def get_timesheet_by_id(db: Session, timesheet_id: int):
    """Get a single timesheet by ID with formatted response."""
    db_ts = (
        db.query(models.TimeSheet)
        .filter(models.TimeSheet.id == timesheet_id, models.TimeSheet.is_active == True)
        .first()
    )
    if not db_ts:
        raise HTTPException(status_code=404, detail="Timesheet not found or inactive")

    return serialize_timesheet(db_ts)


def update_timesheet(db: Session, timesheet_id: int, ts_update: schemas.TimeSheetUpdate, current_user):
    """Update an existing timesheet."""
    db_ts = (
        db.query(models.TimeSheet)
        .filter(models.TimeSheet.id == timesheet_id, models.TimeSheet.is_active == True)
        .first()
    )
    if not db_ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")

    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name == "staff" and db_ts.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied: cannot update this timesheet.")

    if group_name == "company":
        company = db.query(models.Company).filter(models.Company.user_id == current_user.id, models.Company.is_active == True).first()
        staff_ids = (
            db.query(models.User.id)
            .join(models.CompanyUser)
            .filter(models.CompanyUser.company_id == company.id, models.CompanyUser.is_active == True)
            .all()
        )
        staff_ids = [s.id for s in staff_ids]
        if db_ts.user_id not in staff_ids:
            raise HTTPException(status_code=403, detail="Access denied: not your company’s timesheet.")

    update_data = ts_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_ts, key, value)

    db.commit()
    db.refresh(db_ts)
    return serialize_timesheet(db_ts)


def delete_timesheet(db: Session, timesheet_id: int, current_user):
    """Soft delete a timesheet (set is_active=False)."""
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"
    if group_name != "admin":
        raise HTTPException(status_code=403, detail="Only administrators can delete timesheets.")

    db_ts = db.query(models.TimeSheet).filter(models.TimeSheet.id == timesheet_id).first()
    if not db_ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")

    db_ts.is_active = False
    db.commit()
    return {"message": f"🗑️ Timesheet with ID {timesheet_id} soft deleted successfully."}


def restore_timesheet(db: Session, timesheet_id: int, current_user):
    """Restore a soft-deleted timesheet."""
    group_name = current_user.user_group.name.lower() if current_user.user_group else "staff"

    if group_name not in ["admin", "company"]:
        raise HTTPException(status_code=403, detail="Only administrators or company users can restore timesheets.")

    db_ts = db.query(models.TimeSheet).filter(models.TimeSheet.id == timesheet_id).first()
    if not db_ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")

    if db_ts.is_active:
        raise HTTPException(status_code=400, detail="Timesheet is already active.")

    db_ts.is_active = True
    db.commit()
    db.refresh(db_ts)
    return serialize_timesheet(db_ts)


def serialize_timesheet(ts: models.TimeSheet):
    return {
        "id": ts.id,
        "user_id": ts.user.id if ts.user else None,
        "username": ts.user.username if ts.user else None,
        "project_id": ts.project.id if ts.project else None,
        "project_name": ts.project.name if ts.project else None,
        "task_id": ts.task.id if ts.task else None,
        "task_title": ts.task.title if ts.task else None,
        "date": ts.date,
        "checkin": ts.checkin,
        "checkout": ts.checkout,
        "details_of_work": ts.details_of_work,
        "is_active": ts.is_active,
        "created_at": ts.created_at,
    }
