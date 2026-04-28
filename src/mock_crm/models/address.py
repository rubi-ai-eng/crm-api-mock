from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from mock_crm.models.base import TimestampedBase
from mock_crm.models.company import Company


class Address(TimestampedBase):
    __tablename__ = "addresses"

    company_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("companies.id"), unique=True, nullable=False
    )
    line1: Mapped[str] = mapped_column(String(255), nullable=False)
    line2: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(128), nullable=False)
    state: Mapped[str | None] = mapped_column(String(128), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    country: Mapped[str] = mapped_column(String(2), nullable=False)

    company: Mapped[Company] = relationship("Company", back_populates="address")
