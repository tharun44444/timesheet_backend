# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlalchemy.orm import Session
# from typing import List
# from app.database import get_db
# from app import crud, schemas, models
# from app.dependencies import get_current_user, require_access

# router = APIRouter(prefix="/timesheets", tags=["Timesheets"])


# @router.post(
#     "/",
#     response_model=schemas.TimeSheetRead,
#     status_code=status.HTTP_201_CREATED,
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def create_timesheet(
#     timesheet: schemas.TimeSheetCreate,
#     db: Session = Depends(get_db),
#     current_user: models.User = Depends(get_current_user),
# ):
#     return crud.timesheet.create_timesheet(db=db, timesheet=timesheet, current_user=current_user)


# @router.get(
#     "/",
#     response_model=List[schemas.TimeSheetRead],
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def list_timesheets(
#     start: int = 0,
#     limit: int = 10,
#     db: Session = Depends(get_db),
#     current_user: models.User = Depends(get_current_user),
# ):
#     return crud.timesheet.get_timesheets(db=db, current_user=current_user, start=start, limit=limit)


# @router.get(
#     "/{timesheet_id}",
#     response_model=schemas.TimeSheetRead,
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def get_timesheet(
#     timesheet_id: int,
#     db: Session = Depends(get_db),
#     current_user: models.User = Depends(get_current_user),
# ):
#     ts = crud.timesheet.get_timesheet_by_id(db=db, timesheet_id=timesheet_id)
#     if not ts:
#         raise HTTPException(status_code=404, detail="Timesheet not found")
#     return ts


# @router.put(
#     "/{timesheet_id}",
#     response_model=schemas.TimeSheetRead,
#     dependencies=[Depends(require_access(["admin", "company", "staff"]))],
# )
# def update_timesheet(
#     timesheet_id: int,
#     ts_update: schemas.TimeSheetUpdate,
#     db: Session = Depends(get_db),
#     current_user: models.User = Depends(get_current_user),
# ):
#     return crud.timesheet.update_timesheet(db=db, timesheet_id=timesheet_id, ts_update=ts_update, current_user=current_user)


# @router.delete(
#     "/{timesheet_id}",
#     status_code=status.HTTP_200_OK,
#     dependencies=[Depends(require_access(["admin"]))],
# )
# def delete_timesheet(
#     timesheet_id: int,
#     db: Session = Depends(get_db),
#     current_user: models.User = Depends(get_current_user),
# ):
#     return crud.timesheet.delete_timesheet(db=db, timesheet_id=timesheet_id, current_user=current_user)


# @router.put(
#     "/{timesheet_id}/restore",
#     response_model=schemas.TimeSheetRead,
#     status_code=status.HTTP_200_OK,
#     dependencies=[Depends(require_access(["admin", "company"]))],
# )
# def restore_timesheet(
#     timesheet_id: int,
#     db: Session = Depends(get_db),
#     current_user: models.User = Depends(get_current_user),
# ):
#     return crud.timesheet.restore_timesheet(db=db, timesheet_id=timesheet_id, current_user=current_user)


from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud, schemas, models
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/timesheets", tags=["Timesheets"])

@router.post(
    "/",
    response_model=schemas.TimeSheetRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def create_timesheet(
    timesheet: schemas.TimeSheetCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    
    return crud.timesheet.create_timesheet(
        db=db,
        timesheet=timesheet,
        current_user=current_user
    )


@router.get(
    "/",
    response_model=List[schemas.TimeSheetRead],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def list_timesheets(
    start: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    
    return crud.timesheet.get_timesheets(
        db=db,
        current_user=current_user,
        start=start,
        limit=limit
    )


@router.get(
    "/{timesheet_id}",
    response_model=schemas.TimeSheetRead,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_timesheet(
    timesheet_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    
    ts = crud.timesheet.get_timesheet_by_id(db=db, timesheet_id=timesheet_id)
    if not ts:
        raise HTTPException(status_code=404, detail="Timesheet not found")
    return ts

@router.put(
    "/{timesheet_id}",
    response_model=schemas.TimeSheetRead,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def update_timesheet(
    timesheet_id: int,
    ts_update: schemas.TimeSheetUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    
    return crud.timesheet.update_timesheet(
        db=db,
        timesheet_id=timesheet_id,
        ts_update=ts_update,
        current_user=current_user
    )


@router.delete(
    "/{timesheet_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin"]))],
)
def delete_timesheet(
    timesheet_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    
    return crud.timesheet.delete_timesheet(
        db=db,
        timesheet_id=timesheet_id,
        current_user=current_user
    )


@router.put(
    "/{timesheet_id}/restore",
    response_model=schemas.TimeSheetRead,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def restore_timesheet(
    timesheet_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    
    return crud.timesheet.restore_timesheet(
        db=db,
        timesheet_id=timesheet_id,
        current_user=current_user
    )
