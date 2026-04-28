from decimal import Decimal

from sqlalchemy.orm import Session

from mock_crm.models.address import Address
from mock_crm.models.company import Company
from mock_crm.models.contact import Contact
from mock_crm.models.deal import Deal
from mock_crm.models.deal_contact import DealContact
from mock_crm.seed.data import ADDRESSES, COMPANIES, CONTACTS, DEALS


def load_seed(session: Session) -> None:
    """Idempotent: skips records that already exist by primary key."""
    for c in COMPANIES:
        if session.get(Company, c.id) is None:
            session.add(
                Company(id=c.id, name=c.name, domain=c.domain, industry=c.industry, size=c.size)
            )
    session.flush()
    for a in ADDRESSES:
        if session.get(Address, a.id) is None:
            session.add(Address(
                id=a.id, company_id=a.company_id, line1=a.line1, line2=a.line2,
                city=a.city, state=a.state, postal_code=a.postal_code, country=a.country,
            ))
    session.flush()
    for ct in CONTACTS:
        if session.get(Contact, ct.id) is None:
            session.add(Contact(
                id=ct.id, company_id=ct.company_id, first_name=ct.first_name,
                last_name=ct.last_name, email=ct.email, phone=ct.phone, title=ct.title,
            ))
    session.flush()
    for d in DEALS:
        if session.get(Deal, d.id) is None:
            session.add(Deal(
                id=d.id, name=d.name, stage=d.stage,
                amount=Decimal(d.amount) if d.amount else None,
                currency=d.currency,
            ))
            session.flush()
            for cid in d.contact_ids:
                session.add(DealContact(deal_id=d.id, contact_id=cid))
    session.flush()
