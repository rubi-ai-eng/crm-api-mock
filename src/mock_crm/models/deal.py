import datetime as dt
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from mock_crm.models.base import TimestampedBase

if TYPE_CHECKING:
    from mock_crm.models.deal_contact import DealContact


class Deal(TimestampedBase):
    __tablename__ = "deals"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    stage: Mapped[str] = mapped_column(String(32), nullable=False)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
    close_date: Mapped[dt.date | None] = mapped_column(Date, nullable=True)

    deal_contacts: Mapped[list["DealContact"]] = relationship(
        "DealContact", back_populates="deal", cascade="all, delete-orphan"
    )
