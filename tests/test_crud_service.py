import datetime as dt

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from mock_crm.models.address import Address  # noqa: F401 — registers mapper
from mock_crm.models.base import Base
from mock_crm.models.company import Company
from mock_crm.models.contact import Contact  # noqa: F401 — registers mapper
from mock_crm.models.deal import Deal  # noqa: F401 — registers mapper
from mock_crm.models.deal_contact import DealContact  # noqa: F401 — registers mapper
from mock_crm.services.crud import (
    create_record,
    get_record,
    list_records,
    soft_delete_record,
    update_record,
)
from mock_crm.services.pagination import CursorValue


@pytest.fixture
def session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path}/t.db", future=True)
    Base.metadata.create_all(engine)
    Session_ = sessionmaker(engine)
    with Session_() as s:
        yield s


def test_create_get(session):
    c = create_record(session, Company, {"name": "Acme"})
    session.commit()
    fetched = get_record(session, Company, c.id)
    assert fetched is not None and fetched.name == "Acme"


def test_get_returns_none_when_soft_deleted(session):
    c = create_record(session, Company, {"name": "Acme"})
    session.commit()
    soft_delete_record(session, c)
    session.commit()
    assert get_record(session, Company, c.id) is None
    assert get_record(session, Company, c.id, include_deleted=True) is not None


def test_update_bumps_updated_at(session):
    c = create_record(session, Company, {"name": "Acme"})
    session.commit()
    before = c.updated_at
    update_record(session, c, {"domain": "acme.com"})
    session.commit()
    session.refresh(c)
    assert c.domain == "acme.com"
    assert c.updated_at >= before


def test_list_orders_and_paginates(session):
    for i in range(5):
        create_record(session, Company, {"name": f"C{i}"})
        session.commit()
    rows, has_more = list_records(session, Company, limit=2, cursor=None)
    assert len(rows) == 2 and has_more is True
    cursor = CursorValue(updated_at=rows[-1].updated_at, id=rows[-1].id)
    rows2, has_more2 = list_records(session, Company, limit=2, cursor=cursor)
    assert len(rows2) == 2 and has_more2 is True
    cursor2 = CursorValue(updated_at=rows2[-1].updated_at, id=rows2[-1].id)
    rows3, has_more3 = list_records(session, Company, limit=2, cursor=cursor2)
    assert len(rows3) == 1 and has_more3 is False


def test_list_filters_updated_since(session):
    c1 = create_record(session, Company, {"name": "C1"})
    session.commit()
    threshold = dt.datetime.now(dt.UTC)
    import time
    time.sleep(0.05)
    c2 = create_record(session, Company, {"name": "C2"})
    session.commit()
    rows, _ = list_records(session, Company, limit=50, cursor=None, updated_since=threshold)
    ids = {r.id for r in rows}
    assert c2.id in ids and c1.id not in ids


def test_list_excludes_deleted_by_default(session):
    c = create_record(session, Company, {"name": "C"})
    session.commit()
    soft_delete_record(session, c)
    session.commit()
    rows, _ = list_records(session, Company, limit=50, cursor=None)
    assert all(r.id != c.id for r in rows)
    rows2, _ = list_records(session, Company, limit=50, cursor=None, include_deleted=True)
    assert any(r.id == c.id for r in rows2)
