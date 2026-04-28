import datetime as dt
from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from mock_crm.models.address import Address
from mock_crm.models.company import Company
from mock_crm.schemas.address import AddressCreate, AddressRead, AddressUpdate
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


def make_addresses_router(
    get_session: Callable[[], Session],
    auth_dep: Callable[..., None],
) -> APIRouter:
    r = APIRouter(prefix="/v1/addresses", tags=["addresses"])

    @r.get("", response_model=ListResponse[AddressRead])
    def list_addresses(
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
        limit: int = Query(50, ge=1, le=200),
        cursor: str | None = None,
        updated_since: dt.datetime | None = None,
        include_deleted: bool = False,
    ) -> ListResponse[AddressRead]:
        try:
            cur = decode_cursor(cursor)
        except ValueError as e:
            raise HTTPException(
                400,
                detail={"error": {"code": "validation_error", "message": str(e)}},
            ) from e
        rows, has_more = list_records(
            session,
            Address,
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
        return ListResponse[AddressRead](
            data=[AddressRead.model_validate(x) for x in rows],
            next_cursor=next_cursor,
            has_more=has_more,
        )

    @r.get("/{address_id}", response_model=AddressRead)
    def get_address(
        address_id: str,
        include_deleted: bool = False,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> AddressRead:
        obj = get_record(session, Address, address_id, include_deleted=include_deleted)
        if obj is None:
            raise _not_found("Address", address_id)
        return AddressRead.model_validate(obj)

    @r.post("", response_model=AddressRead, status_code=status.HTTP_201_CREATED)
    def create_address(
        payload: AddressCreate,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> AddressRead:
        if get_record(session, Company, payload.company_id) is None:
            raise _not_found("Company", payload.company_id)
        try:
            obj = create_record(session, Address, payload.model_dump())
            session.commit()
        except IntegrityError as e:
            session.rollback()
            raise HTTPException(
                409,
                detail={
                    "error": {
                        "code": "conflict",
                        "message": "Address already exists for this company",
                    }
                },
            ) from e
        return AddressRead.model_validate(obj)

    @r.patch("/{address_id}", response_model=AddressRead)
    def patch_address(
        address_id: str,
        payload: AddressUpdate,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> AddressRead:
        obj = get_record(session, Address, address_id)
        if obj is None:
            raise _not_found("Address", address_id)
        update_record(session, obj, payload.model_dump(exclude_unset=True))
        session.commit()
        return AddressRead.model_validate(obj)

    @r.delete("/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_address(
        address_id: str,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> Response:
        obj = get_record(session, Address, address_id)
        if obj is None:
            raise _not_found("Address", address_id)
        soft_delete_record(session, obj)
        session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return r
