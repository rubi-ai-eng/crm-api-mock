import datetime as dt

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from mock_crm.models.base import Base
from mock_crm.models.contact import Contact
from mock_crm.models.deal import Deal


class DealContact(Base):
    __tablename__ = "deal_contacts"

    deal_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("deals.id"), primary_key=True
    )
    contact_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("contacts.id"), primary_key=True
    )
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    deal: Mapped[Deal] = relationship("Deal", back_populates="deal_contacts")
    contact: Mapped[Contact] = relationship("Contact", back_populates="deal_contacts")
