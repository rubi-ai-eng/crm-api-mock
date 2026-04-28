# Import all models so SQLAlchemy's mapper registry is fully populated.
# Any code that calls Base.metadata.create_all() must ensure these imports
# have run first — importing this package satisfies that requirement.
from mock_crm.models.address import Address
from mock_crm.models.base import Base, TimestampedBase
from mock_crm.models.company import Company
from mock_crm.models.contact import Contact
from mock_crm.models.deal import Deal
from mock_crm.models.deal_contact import DealContact

__all__ = [
    "Address",
    "Base",
    "Company",
    "Contact",
    "Deal",
    "DealContact",
    "TimestampedBase",
]
