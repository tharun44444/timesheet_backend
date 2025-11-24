from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.user_groups import UserGroupCreate, UserGroupUpdate, UserGroupRead
from app.crud import user_groups as crud_user_groups
from app.dependencies import require_group

router = APIRouter(prefix="/user-groups", tags=["User Groups"])


@router.post("/", response_model=UserGroupRead, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_group(["admin"]))])
def create_user_group(group: UserGroupCreate, db: Session = Depends(get_db)):
    return crud_user_groups.create_user_group(db=db, group=group)


@router.get("/", response_model=List[UserGroupRead],
            dependencies=[Depends(require_group(["admin", "company"]))])
def list_user_groups(db: Session = Depends(get_db), start: int = 0, limit: int = 100):
    return crud_user_groups.get_user_groups(db=db, start=start, limit=limit)


@router.get("/{group_id}", response_model=UserGroupRead,
            dependencies=[Depends(require_group(["admin", "company"]))])
def get_user_group(group_id: int, db: Session = Depends(get_db)):
    return crud_user_groups.get_user_group_by_id(db=db, group_id=group_id)


@router.put("/{group_id}", response_model=UserGroupRead,
            dependencies=[Depends(require_group(["admin"]))])
def update_user_group(group_id: int, group: UserGroupUpdate, db: Session = Depends(get_db)):
    return crud_user_groups.update_user_group(db=db, group_id=group_id, group_update=group)


@router.delete("/{group_id}", dependencies=[Depends(require_group(["admin"]))])
def delete_user_group(group_id: int, db: Session = Depends(get_db)):
    return crud_user_groups.delete_user_group(db=db, group_id=group_id)


@router.put("/{group_id}/restore", response_model=UserGroupRead,
            dependencies=[Depends(require_group(["admin"]))])
def restore_user_group(group_id: int, db: Session = Depends(get_db)):
    return crud_user_groups.restore_user_group(db=db, group_id=group_id)
