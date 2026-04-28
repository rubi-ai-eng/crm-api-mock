import datetime as dt
from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from mock_crm.models.company import Company
from mock_crm.models.contact import Contact
from mock_crm.schemas.contact import ContactCreate, ContactRead, ContactUpdate
from mock_crm.schemas.pagination import ListResponse
from mock_crm.services.crud import (
    create_record,
    get_record,
    list_records,
    soft_delete_record,
    update_record,
)
from mock_crm.services.pagination import CursorValue, decode_cursor, encode_cursor


def _not_found(resource: str, rid: str) -> HTTPException:
    return HTTPException(
        404,
        detail={"error": {"code": "not_found", "message": f"{resource} {rid} not found"}},
    )


def make_contacts_router(
    get_session: Callable[[], Session],
    auth_dep: Callable[..., None],
) -> APIRouter:
    r = APIRouter(prefix="/v1/contacts", tags=["contacts"])

    @r.get("", response_model=ListResponse[ContactRead])
    def list_contacts(
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
        limit: int = Query(50, ge=1, le=200),
        cursor: str | None = None,
        updated_since: dt.datetime | None = None,
        include_deleted: bool = False,
    ) -> ListResponse[ContactRead]:
        try:
            cur = decode_cursor(cursor)
        except ValueError as e:
            raise HTTPException(
                400,
                detail={"error": {"code": "validation_error", "message": str(e)}},
            ) from e
        rows, has_more = list_records(
            session,
            Contact,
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
        return ListResponse[ContactRead](
            data=[ContactRead.model_validate(x) for x in rows],
            next_cursor=next_cursor,
            has_more=has_more,
        )

    @r.get("/{contact_id}", response_model=ContactRead)
    def get_contact(
        contact_id: str,
        include_deleted: bool = False,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> ContactRead:
        obj = get_record(session, Contact, contact_id, include_deleted=include_deleted)
        if obj is None:
            raise _not_found("Contact", contact_id)
        return ContactRead.model_validate(obj)

    @r.post("", response_model=ContactRead, status_code=status.HTTP_201_CREATED)
    def create_contact(
        payload: ContactCreate,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> ContactRead:
        if get_record(session, Company, payload.company_id) is None:
            raise _not_found("Company", payload.company_id)
        obj = create_record(session, Contact, payload.model_dump())
        session.commit()
        return ContactRead.model_validate(obj)

    @r.patch("/{contact_id}", response_model=ContactRead)
    def patch_contact(
        contact_id: str,
        payload: ContactUpdate,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> ContactRead:
        obj = get_record(session, Contact, contact_id)
        if obj is None:
            raise _not_found("Contact", contact_id)
        data = payload.model_dump(exclude_unset=True)
        if "company_id" in data and get_record(session, Company, data["company_id"]) is None:
            raise _not_found("Company", data["company_id"])
        update_record(session, obj, data)
        session.commit()
        return ContactRead.model_validate(obj)

    @r.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_contact(
        contact_id: str,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> Response:
        obj = get_record(session, Contact, contact_id)
        if obj is None:
            raise _not_found("Contact", contact_id)
        soft_delete_record(session, obj)
        session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return r
