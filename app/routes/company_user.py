from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.company_user import CompanyUserCreate, CompanyUserUpdate, CompanyUserRead
from app.crud import company_user as crud_company_user
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/company-users", tags=["Company Users"])


@router.post(
    "/",
    response_model=CompanyUserRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def create_company_user(
    company_user: CompanyUserCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company_user.create_company_user(db=db, company_user=company_user, current_user=current_user)


@router.get(
    "/",
    response_model=List[CompanyUserRead],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def list_company_users(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    start: int = 0,
    limit: int = 10,
):
    return crud_company_user.get_company_users(db=db, current_user=current_user, start=start, limit=limit)


@router.get(
    "/{company_user_id}",
    response_model=CompanyUserRead,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_company_user(
    company_user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company_user.get_company_user(db=db, company_user_id=company_user_id, current_user=current_user)


@router.put(
    "/{company_user_id}",
    response_model=CompanyUserRead,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def update_company_user(
    company_user_id: int,
    company_user: CompanyUserUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company_user.update_company_user(
        db=db, company_user_id=company_user_id, company_user=company_user, current_user=current_user
    )


@router.delete(
    "/{company_user_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin"]))],
)
def delete_company_user(
    company_user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company_user.delete_company_user(db=db, company_user_id=company_user_id, current_user=current_user)


@router.put(
    "/{company_user_id}/restore",
    response_model=CompanyUserRead,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def restore_company_user(
    company_user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company_user.restore_company_user(db=db, company_user_id=company_user_id, current_user=current_user)


@router.get(
    "/company/{company_id}",
    response_model=List[CompanyUserRead],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_company_users_by_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company_user.get_company_users_by_company_id(db=db, company_id=company_id)
