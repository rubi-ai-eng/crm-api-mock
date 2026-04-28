from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from mock_crm.models.address import Address
from mock_crm.models.base import Base
from mock_crm.models.company import Company
from mock_crm.models.contact import Contact
from mock_crm.models.deal import Deal
from mock_crm.models.deal_contact import DealContact


def _session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path}/t.db", future=True)
    Base.metadata.create_all(engine)
    return sessionmaker(engine)()


def test_company_address_one_to_one(tmp_path):
    s = _session(tmp_path)
    c = Company(name="Acme")
    a = Address(company=c, line1="1 Main", city="NYC", country="US")
    s.add(c)
    s.commit()
    assert a.company_id == c.id
    assert c.address.id == a.id


def test_company_contacts_one_to_many(tmp_path):
    s = _session(tmp_path)
    c = Company(name="Acme")
    c.contacts = [
        Contact(first_name="A", last_name="B"),
        Contact(first_name="C", last_name="D"),
    ]
    s.add(c)
    s.commit()
    assert len(c.contacts) == 2


def test_deal_contacts_many_to_many(tmp_path):
    s = _session(tmp_path)
    co = Company(name="Acme")
    c1 = Contact(first_name="A", last_name="B", company=co)
    c2 = Contact(first_name="C", last_name="D", company=co)
    d = Deal(name="Deal 1", stage="prospect")
    s.add_all([co, c1, c2, d])
    s.flush()
    s.add_all([
        DealContact(deal_id=d.id, contact_id=c1.id),
        DealContact(deal_id=d.id, contact_id=c2.id),
    ])
    s.commit()
    s.refresh(d)
    assert {dc.contact_id for dc in d.deal_contacts} == {c1.id, c2.id}
