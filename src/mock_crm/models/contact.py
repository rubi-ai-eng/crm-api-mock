from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from mock_crm.models.base import TimestampedBase
from mock_crm.models.company import Company

if TYPE_CHECKING:
    from mock_crm.models.deal_contact import DealContact


class Contact(TimestampedBase):
    __tablename__ = "contacts"

    company_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("companies.id"), nullable=False
    )
    first_name: Mapped[str] = mapped_column(String(128), nullable=False)
    last_name: Mapped[str] = mapped_column(String(128), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)

    company: Mapped[Company] = relationship("Company", back_populates="contacts")
    deal_contacts: Mapped[list["DealContact"]] = relationship(
        "DealContact", back_populates="contact", cascade="all, delete-orphan"
    )
