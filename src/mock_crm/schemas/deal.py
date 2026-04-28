import datetime as dt
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class DealStage(StrEnum):
    PROSPECT = "prospect"
    QUALIFIED = "qualified"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    WON = "won"
    LOST = "lost"


class DealBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    stage: DealStage
    amount: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    close_date: dt.date | None = None


class DealCreate(DealBase):
    pass


class DealUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    stage: DealStage | None = None
    amount: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    close_date: dt.date | None = None


class DealRead(DealBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    contact_ids: list[str] = []
    created_at: dt.datetime
    updated_at: dt.datetime
    deleted_at: dt.datetime | None = None
