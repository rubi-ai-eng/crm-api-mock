import datetime as dt
from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from mock_crm.models.company import Company
from mock_crm.schemas.company import CompanyCreate, CompanyRead, CompanyUpdate
from mock_crm.schemas.pagination import ListResponse
from mock_crm.services.crud import (
    create_record,
    get_record,
    list_records,
    soft_delete_record,
    update_record,
)
from mock_crm.services.pagination import CursorValue, decode_cursor, encode_cursor


def _not_found(company_id: str) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail={
            "error": {"code": "not_found", "message": f"Company {company_id} not found"}
        },
    )


def make_companies_router(
    get_session: Callable[[], Session],
    auth_dep: Callable[..., None],
) -> APIRouter:
    r = APIRouter(prefix="/v1/companies", tags=["companies"])

    @r.get("", response_model=ListResponse[CompanyRead])
    def list_companies(
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
        limit: int = Query(50, ge=1, le=200),
        cursor: str | None = None,
        updated_since: dt.datetime | None = None,
        include_deleted: bool = False,
    ) -> ListResponse[CompanyRead]:
        try:
            cur = decode_cursor(cursor)
        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail={"error": {"code": "validation_error", "message": str(e)}},
            ) from e
        rows, has_more = list_records(
            session,
            Company,
            limit=limit,
            cursor=cur,
            updated_since=updated_since,
            include_deleted=include_deleted,
        )
        next_cursor = (
            encode_cursor(CursorValue(updated_at=rows[-1].updated_at, id=rows[-1].id))
            if has_more and rows
            else None
        )
        return ListResponse[CompanyRead](
            data=[CompanyRead.model_validate(x) for x in rows],
            next_cursor=next_cursor,
            has_more=has_more,
        )

    @r.get("/{company_id}", response_model=CompanyRead)
    def get_company(
        company_id: str,
        include_deleted: bool = False,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> CompanyRead:
        obj = get_record(session, Company, company_id, include_deleted=include_deleted)
        if obj is None:
            raise _not_found(company_id)
        return CompanyRead.model_validate(obj)

    @r.post("", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
    def create_company(
        payload: CompanyCreate,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> CompanyRead:
        obj = create_record(session, Company, payload.model_dump())
        session.commit()
        return CompanyRead.model_validate(obj)

    @r.patch("/{company_id}", response_model=CompanyRead)
    def patch_company(
        company_id: str,
        payload: CompanyUpdate,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> CompanyRead:
        obj = get_record(session, Company, company_id)
        if obj is None:
            raise _not_found(company_id)
        update_record(session, obj, payload.model_dump(exclude_unset=True))
        session.commit()
        return CompanyRead.model_validate(obj)

    @r.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_company(
        company_id: str,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> Response:
        obj = get_record(session, Company, company_id)
        if obj is None:
            raise _not_found(company_id)
        soft_delete_record(session, obj)
        session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return r
