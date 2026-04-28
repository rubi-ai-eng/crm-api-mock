import datetime as dt
from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from mock_crm.models.contact import Contact
from mock_crm.models.deal import Deal
from mock_crm.models.deal_contact import DealContact
from mock_crm.schemas.deal import DealCreate, DealRead, DealUpdate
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


def _to_read(deal: Deal) -> DealRead:
    return DealRead.model_validate({
        "id": deal.id,
        "name": deal.name,
        "stage": deal.stage,
        "amount": deal.amount,
        "currency": deal.currency,
        "close_date": deal.close_date,
        "created_at": deal.created_at,
        "updated_at": deal.updated_at,
        "deleted_at": deal.deleted_at,
        "contact_ids": [dc.contact_id for dc in deal.deal_contacts],
    })


def make_deals_router(
    get_session: Callable[[], Session],
    auth_dep: Callable[..., None],
) -> APIRouter:
    r = APIRouter(prefix="/v1/deals", tags=["deals"])

    @r.get("", response_model=ListResponse[DealRead])
    def list_deals(
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
        limit: int = Query(50, ge=1, le=200),
        cursor: str | None = None,
        updated_since: dt.datetime | None = None,
        include_deleted: bool = False,
    ) -> ListResponse[DealRead]:
        try:
            cur = decode_cursor(cursor)
        except ValueError as e:
            raise HTTPException(
                400,
                detail={"error": {"code": "validation_error", "message": str(e)}},
            ) from e
        rows, has_more = list_records(
            session,
            Deal,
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
        return ListResponse[DealRead](
            data=[_to_read(x) for x in rows],
            next_cursor=next_cursor,
            has_more=has_more,
        )

    @r.get("/{deal_id}", response_model=DealRead)
    def get_deal(
        deal_id: str,
        include_deleted: bool = False,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> DealRead:
        obj = get_record(session, Deal, deal_id, include_deleted=include_deleted)
        if obj is None:
            raise _not_found("Deal", deal_id)
        return _to_read(obj)

    @r.post("", response_model=DealRead, status_code=status.HTTP_201_CREATED)
    def create_deal(
        payload: DealCreate,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> DealRead:
        data = payload.model_dump()
        if hasattr(data["stage"], "value"):
            data["stage"] = data["stage"].value
        obj = create_record(session, Deal, data)
        session.commit()
        session.refresh(obj)
        return _to_read(obj)

    @r.patch("/{deal_id}", response_model=DealRead)
    def patch_deal(
        deal_id: str,
        payload: DealUpdate,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> DealRead:
        obj = get_record(session, Deal, deal_id)
        if obj is None:
            raise _not_found("Deal", deal_id)
        data = payload.model_dump(exclude_unset=True)
        if "stage" in data and hasattr(data["stage"], "value"):
            data["stage"] = data["stage"].value
        update_record(session, obj, data)
        session.commit()
        session.refresh(obj)
        return _to_read(obj)

    @r.delete("/{deal_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_deal(
        deal_id: str,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> Response:
        obj = get_record(session, Deal, deal_id)
        if obj is None:
            raise _not_found("Deal", deal_id)
        soft_delete_record(session, obj)
        session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    @r.post("/{deal_id}/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
    def associate(
        deal_id: str,
        contact_id: str,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> Response:
        deal = get_record(session, Deal, deal_id)
        if deal is None:
            raise _not_found("Deal", deal_id)
        if get_record(session, Contact, contact_id) is None:
            raise _not_found("Contact", contact_id)
        existing = session.get(DealContact, (deal_id, contact_id))
        if existing is None:
            session.add(DealContact(deal_id=deal_id, contact_id=contact_id))
            deal.updated_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
            session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    @r.delete("/{deal_id}/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
    def disassociate(
        deal_id: str,
        contact_id: str,
        _: None = Depends(auth_dep),
        session: Session = Depends(get_session),
    ) -> Response:
        deal = get_record(session, Deal, deal_id)
        if deal is None:
            raise _not_found("Deal", deal_id)
        existing = session.get(DealContact, (deal_id, contact_id))
        if existing is not None:
            session.delete(existing)
            deal.updated_at = dt.datetime.now(dt.UTC).replace(tzinfo=None)
            session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return r
