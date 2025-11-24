from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas, crud, models
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "/",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin"]))],
)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    return crud.user.create_user(db=db, user=user)


@router.get(
    "/",
    response_model=List[schemas.UserResponse],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def list_users(
    start: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.user.get_users(db=db, current_user=current_user, start=start, limit=limit)


@router.get(
    "/{user_id}",
    response_model=schemas.UserResponse,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_user = crud.user.get_user_by_id(db=db, user_id=user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found or inactive")

    group_name = (current_user.user_group.name.lower() if current_user.user_group else "staff")

    if group_name == "staff" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    if group_name == "company":
        same_company_user = (
            db.query(models.CompanyUser)
            .filter(
                models.CompanyUser.company_id.in_(
                    db.query(models.Company.id).filter(models.Company.user_id == current_user.id)
                ),
                models.CompanyUser.user_id == user_id,
                models.CompanyUser.is_active == True
            )
            .first()
        )
        if not same_company_user:
            raise HTTPException(status_code=403, detail="Access denied: not your company user")

    return db_user


@router.put(
    "/{user_id}",
    response_model=schemas.UserResponse,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def update_user(
    user_id: int,
    user: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.user.update_user(db=db, user_id=user_id, user=user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin"]))],
)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    return crud.user.delete_user(db=db, user_id=user_id)


@router.put(
    "/{user_id}/restore",
    response_model=schemas.UserResponse,
    dependencies=[Depends(require_group(["admin"]))],
)
def restore_user(user_id: int, db: Session = Depends(get_db)):
    return crud.user.restore_user(db=db, user_id=user_id)
