import datetime as dt

import pytest
from pydantic import ValidationError

from mock_crm.schemas.company import CompanyCreate, CompanyRead
from mock_crm.schemas.deal import DealCreate, DealStage
from mock_crm.schemas.pagination import ListResponse


def test_company_create_minimal():
    c = CompanyCreate(name="Acme")
    assert c.name == "Acme"
    assert c.domain is None


def test_company_create_rejects_empty_name():
    with pytest.raises(ValidationError):
        CompanyCreate(name="")


def test_deal_stage_enum():
    d = DealCreate(name="X", stage="prospect")
    assert d.stage == DealStage.PROSPECT
    with pytest.raises(ValidationError):
        DealCreate(name="X", stage="not-a-stage")


def test_list_response_generic():
    payload = ListResponse[CompanyRead](
        data=[
            CompanyRead(
                id="1",
                name="A",
                domain=None,
                industry=None,
                size=None,
                created_at=dt.datetime(2026, 1, 1),
                updated_at=dt.datetime(2026, 1, 1),
                deleted_at=None,
            )
        ],
        next_cursor=None,
        has_more=False,
    )
    assert payload.has_more is False
    assert payload.data[0].name == "A"
