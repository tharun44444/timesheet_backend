# from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
# from sqlalchemy.orm import Session
# from typing import List, Optional
# from datetime import datetime
# import os

# from app.database import get_db
# from app import crud, models, schemas
# from app.schemas.task import TaskCreate, TaskUpdate, TaskRead, TaskSummary
# from app.dependencies import get_current_user, require_access

# router = APIRouter(prefix="/tasks", tags=["Tasks"])

# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)


# @router.post(
#     "/",
#     response_model=TaskRead,
#     status_code=status.HTTP_201_CREATED,
#     dependencies=[Depends(require_access(["admin", "company"]))],
# )
# def create_task(
#     project_id: int = Form(...),
#     user_id: int = Form(...),
#     title: str = Form(...),
#     description: Optional[str] = Form(None),
#     planned_duration_hours: Optional[int] = Form(None),
#     planned_duration_minutes: Optional[int] = Form(None),
#     priority: str = Form(...),
#     reference_image: Optional[UploadFile] = File(None),
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     image_path = None
#     if reference_image:
#         filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{reference_image.filename}"
#         file_path = os.path.join(UPLOAD_DIR, filename)
#         with open(file_path, "wb") as f:
#             f.write(reference_image.file.read())
#         image_path = file_path

#     task_data = TaskCreate(
#         project_id=project_id,
#         user_id=user_id,
#         title=title,
#         description=description,
#         planned_duration_hours=planned_duration_hours,
#         planned_duration_minutes=planned_duration_minutes,
#         priority=priority,
#         reference_image=image_path,
#     )

#     return crud.task.create_task(db=db, task=task_data, current_user=current_user)


# @router.get(
#     "/",
#     response_model=List[TaskRead],
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def list_tasks(
#     start: int = 0,
#     limit: int = 10,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     return crud.task.get_tasks_for_user(db=db, user=current_user, start=start, limit=limit)


# @router.get(
#     "/{task_id}",
#     response_model=TaskRead,
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def get_task(
#     task_id: int,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     task = crud.task.get_task(db=db, task_id=task_id)
#     if not task:
#         raise HTTPException(status_code=404, detail="Task not found")
#     return task


# @router.put(
#     "/{task_id}",
#     response_model=TaskRead,
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def update_task(
#     task_id: int,
#     task: TaskUpdate,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     return crud.task.update_task(db=db, task_id=task_id, task=task, current_user=current_user)


# @router.delete(
#     "/{task_id}",
#     status_code=status.HTTP_200_OK,
#     dependencies=[Depends(require_access(["admin"]))],
# )
# def delete_task(
#     task_id: int,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     return crud.task.delete_task(db=db, task_id=task_id, current_user=current_user)


# @router.put(
#     "/{task_id}/restore",
#     response_model=TaskRead,
#     status_code=status.HTTP_200_OK,
#     dependencies=[Depends(require_access(["admin", "company"]))],
# )
# def restore_task(
#     task_id: int,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     task = db.query(models.Task).filter(models.Task.id == task_id).first()
#     if not task:
#         raise HTTPException(status_code=404, detail="Task not found")
#     if task.is_active:
#         raise HTTPException(status_code=400, detail="Task is already active")
#     task.is_active = True
#     db.commit()
#     db.refresh(task)
#     return task


# @router.get(
#     "/{task_id}/summary",
#     response_model=TaskSummary,
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def get_task_summary(
#     task_id: int,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     return crud.task.get_task_summary(db=db, task_id=task_id)


# @router.put(
#     "/{task_id}/status",
#     response_model=TaskRead,
#     status_code=status.HTTP_200_OK,
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def update_task_status(
#     task_id: int,
#     status_data: schemas.TaskStatusUpdate,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user),
# ):
#     return crud.task.update_task_status(db=db, task_id=task_id, status_data=status_data, current_user=current_user)


from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import os

from app.database import get_db
from app import crud, models, schemas
from app.schemas.task import TaskCreate, TaskUpdate, TaskRead, TaskSummary
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/tasks", tags=["Tasks"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post(
    "/",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def create_task(
    project_id: Optional[int] = Form(None),
    user_id: Optional[int] = Form(None),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    planned_duration_hours: Optional[int] = Form(None),
    planned_duration_minutes: Optional[int] = Form(None),
    priority: str = Form(...),
    reference_image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    image_path = None
    if reference_image:
        filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{reference_image.filename}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        with open(file_path, "wb") as f:
            f.write(reference_image.file.read())
        image_path = file_path

    task_data = TaskCreate(
        project_id=project_id,
        user_id=user_id,
        title=title,
        description=description,
        planned_duration_hours=planned_duration_hours,
        planned_duration_minutes=planned_duration_minutes,
        priority=priority,
        reference_image=image_path,
    )

    return crud.task.create_task(db=db, task=task_data, current_user=current_user)


@router.get(
    "/",
    response_model=List[TaskRead],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def list_tasks(
    start: int = 0,
    limit: int = 10,
    company_id: Optional[int] = None,
    project_id: Optional[int] = None,
    progress: Optional[str] = None,
    username: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.task.get_tasks_for_user(
        db=db,
        user=current_user,
        start=start,
        limit=limit,
        company_id=company_id,
        project_id=project_id,
        progress=progress,
        username=username,
    )


@router.get("/{task_id}", response_model=TaskRead)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = crud.task.get_task(db=db, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int,
    task: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.task.update_task(db=db, task_id=task_id, task=task, current_user=current_user)


@router.delete("/{task_id}", status_code=status.HTTP_200_OK)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.task.delete_task(db=db, task_id=task_id, current_user=current_user)


@router.put("/{task_id}/restore", response_model=TaskRead)
def restore_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.is_active:
        raise HTTPException(status_code=400, detail="Task is already active")
    task.is_active = True
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}/summary", response_model=TaskSummary)
def get_task_summary(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.task.get_task_summary(db=db, task_id=task_id)


@router.put("/{task_id}/status", response_model=TaskRead)
def update_task_status(
    task_id: int,
    status_data: schemas.TaskStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.task.update_task_status(db=db, task_id=task_id, status_data=status_data, current_user=current_user)
