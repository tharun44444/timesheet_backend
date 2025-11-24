from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyRead
from app.crud import company as crud_company
from app.dependencies import get_current_user, require_group

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.post(
    "/",
    response_model=CompanyRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def create_company(
    company: CompanyCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company.create_company(db=db, company=company, current_user=current_user)


@router.get(
    "/",
    response_model=List[CompanyRead],
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_companies(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    start: int = 0,
    limit: int = 10,
):
    return crud_company.get_companies(db=db, current_user=current_user, start=start, limit=limit)


@router.get(
    "/{company_id}",
    response_model=CompanyRead,
    dependencies=[Depends(require_group(["admin", "company", "staff"]))],
)
def get_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company.get_company(db=db, company_id=company_id, current_user=current_user)


@router.put(
    "/{company_id}",
    response_model=CompanyRead,
    dependencies=[Depends(require_group(["admin"]))],
)
def update_company(
    company_id: int,
    company: CompanyUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company.update_company(db=db, company_id=company_id, company_update=company, current_user=current_user)


@router.delete(
    "/{company_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin"]))],
)
def delete_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company.delete_company(db=db, company_id=company_id, current_user=current_user)


@router.put(
    "/{company_id}/restore",
    response_model=CompanyRead,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_group(["admin", "company"]))],
)
def restore_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud_company.restore_company(db=db, company_id=company_id, current_user=current_user)
