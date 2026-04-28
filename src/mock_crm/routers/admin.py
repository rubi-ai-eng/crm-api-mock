import os
from collections.abc import Callable

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from mock_crm.models.address import Address
from mock_crm.models.company import Company
from mock_crm.models.contact import Contact
from mock_crm.models.deal import Deal
from mock_crm.models.deal_contact import DealContact
from mock_crm.seed.loader import load_seed


def make_admin_router(
    get_session: Callable, get_settings: Callable, admin_dep: Callable
) -> APIRouter:
    r = APIRouter(prefix="/admin", tags=["admin"])

    @r.get("/health")
    def health(session: Session = Depends(get_session)):
        count = session.query(Company).count()
        settings = get_settings()
        db_size = 0
        if settings.database_url.startswith("sqlite:///"):
            path = settings.database_url.removeprefix("sqlite:///")
            try:
                db_size = os.path.getsize(path)
            except OSError:
                db_size = 0
        return {"status": "ok", "seed_loaded": count > 0, "db_size_bytes": db_size}

    @r.post("/reset", status_code=status.HTTP_204_NO_CONTENT)
    def reset(_: None = Depends(admin_dep), session: Session = Depends(get_session)) -> Response:
        # Wipe in dependency order
        session.query(DealContact).delete()
        session.query(Deal).delete()
        session.query(Contact).delete()
        session.query(Address).delete()
        session.query(Company).delete()
        session.flush()
        load_seed(session)
        session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return r
