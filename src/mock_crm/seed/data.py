import uuid
from dataclasses import dataclass, field

NS = uuid.uuid5(uuid.NAMESPACE_DNS, "seed.rubi-takehome-mock")


def _id(label: str) -> str:
    return str(uuid.uuid5(NS, label))


@dataclass
class CompanySeed:
    id: str
    name: str
    domain: str | None = None
    industry: str | None = None
    size: str | None = None


@dataclass
class AddressSeed:
    id: str
    company_id: str
    line1: str
    city: str
    country: str
    state: str | None = None
    postal_code: str | None = None
    line2: str | None = None


@dataclass
class ContactSeed:
    id: str
    company_id: str
    first_name: str
    last_name: str
    email: str | None = None
    phone: str | None = None
    title: str | None = None


@dataclass
class DealSeed:
    id: str
    name: str
    stage: str
    amount: str | None = None
    currency: str | None = None
    contact_ids: list[str] = field(default_factory=list)


COMPANIES: list[CompanySeed] = [
    # Group 1
    CompanySeed(_id("c-acme-1"), "ACME Corporation, Inc.", "acme.com", "Manufacturing", "501-1000"),
    CompanySeed(_id("c-acme-2"), "Acme Corp.", "acmecorp.com", "Retail", "51-200"),
    CompanySeed(
        _id("c-acme-3"), "ACME Industries LLC", "acme-industries.com", "Industrial", "1001-5000"
    ),
    # Group 2
    CompanySeed(_id("c-globex-1"), "Globex Corporation", "globex.com", "Technology", "201-500"),
    CompanySeed(_id("c-globex-2"), "Globex Corp", "globex.com", "Technology", "201-500"),
    CompanySeed(_id("c-globex-3"), "Globex", "globex.com", "Technology", "201-500"),
    # Group 3
    CompanySeed(_id("c-initech-1"), "Initech", "initech.com", "Software", "11-50"),
    CompanySeed(_id("c-initech-2"), "Initech Software", "initechsoftware.io", "Software", "1-10"),
    # Group 4
    CompanySeed(_id("c-hooli"), "Hooli", "hooli.xyz", "Technology", "5001-10000"),
    CompanySeed(_id("c-pied-piper"), "Pied Piper", "piedpiper.com", "Technology", "11-50"),
    CompanySeed(_id("c-stark"), "Stark Industries", "stark.com", "Defense", "10000+"),
    CompanySeed(_id("c-wayne"), "Wayne Enterprises", "wayne.com", "Conglomerate", "10000+"),
    CompanySeed(_id("c-cyberdyne"), "Cyberdyne Systems", "cyberdyne.com", "Robotics", "201-500"),
]

ADDRESSES: list[AddressSeed] = [
    AddressSeed(_id("a-acme-1"), _id("c-acme-1"), "1 Acme Plaza", "New York", "US", "NY", "10001"),
    AddressSeed(
        _id("a-acme-2"), _id("c-acme-2"), "200 Retail Way", "Chicago", "US", "IL", "60601"
    ),
    AddressSeed(
        _id("a-acme-3"), _id("c-acme-3"), "55 Industrial Rd", "Detroit", "US", "MI", "48201"
    ),
    AddressSeed(
        _id("a-globex-1"),
        _id("c-globex-1"),
        "1 Globex Blvd",
        "San Francisco",
        "US",
        "CA",
        "94107",
    ),
    AddressSeed(
        _id("a-globex-2"), _id("c-globex-2"), "2 Globex Way", "Springfield", "US", "OR", "97401"
    ),
    AddressSeed(
        _id("a-globex-3"), _id("c-globex-3"), "3 Globex Park", "Cypress Creek", "US", "TX", "76502"
    ),
    AddressSeed(
        _id("a-initech-1"), _id("c-initech-1"), "9 Initech Dr", "Austin", "US", "TX", "78701"
    ),
    AddressSeed(
        _id("a-initech-2"), _id("c-initech-2"), "10 Software Ln", "Austin", "US", "TX", "78702"
    ),
    AddressSeed(
        _id("a-hooli"), _id("c-hooli"), "1 Hooli Way", "Palo Alto", "US", "CA", "94301"
    ),
    AddressSeed(
        _id("a-piedpiper"),
        _id("c-pied-piper"),
        "5230 Newell Rd",
        "Palo Alto",
        "US",
        "CA",
        "94303",
    ),
    AddressSeed(
        _id("a-stark"), _id("c-stark"), "10880 Malibu Point", "Malibu", "US", "CA", "90265"
    ),
    AddressSeed(
        _id("a-wayne"), _id("c-wayne"), "1007 Mountain Dr", "Gotham", "US", "NJ", "07001"
    ),
    AddressSeed(
        _id("a-cyberdyne"),
        _id("c-cyberdyne"),
        "18144 El Camino Real",
        "Sunnyvale",
        "US",
        "CA",
        "94087",
    ),
]

CONTACTS: list[ContactSeed] = [
    ContactSeed(
        _id("ct-acme1-a"), _id("c-acme-1"), "Wile", "Coyote", "wile@acme.com", "555-0100", "CEO"
    ),
    ContactSeed(
        _id("ct-acme2-a"), _id("c-acme-2"), "Road", "Runner", "rr@acmecorp.com", "555-0200", "COO"
    ),
    ContactSeed(
        _id("ct-globex1-a"),
        _id("c-globex-1"),
        "Hank",
        "Scorpio",
        "hank@globex.com",
        "555-0300",
        "CEO",
    ),
    ContactSeed(
        _id("ct-globex2-a"),
        _id("c-globex-2"),
        "Frank",
        "Grimes",
        "frank@globex.com",
        "555-0301",
        "Director",
    ),
    ContactSeed(
        _id("ct-globex3-a"),
        _id("c-globex-3"),
        "Lenny",
        "Leonard",
        "lenny@globex.com",
        "555-0302",
        "Manager",
    ),
    ContactSeed(
        _id("ct-acme3-a"),
        _id("c-acme-3"),
        "Marvin",
        "Acme",
        "marvin@acme-industries.com",
        "555-0150",
        "VP Operations",
    ),
    ContactSeed(
        _id("ct-initech2-a"),
        _id("c-initech-2"),
        "Peter",
        "Gibbons",
        "peter@initechsoftware.io",
        "555-0901",
        "Engineer",
    ),
    ContactSeed(
        _id("ct-hooli-a"), _id("c-hooli"), "Gavin", "Belson", "gavin@hooli.xyz", "555-0400", "CEO"
    ),
    ContactSeed(
        _id("ct-hooli-b"), _id("c-hooli"), "Jared", "Dunn", "jared@hooli.xyz", "555-0401", "VP"
    ),
    ContactSeed(
        _id("ct-pp-a"),
        _id("c-pied-piper"),
        "Richard",
        "Hendricks",
        "richard@piedpiper.com",
        "555-0500",
        "CEO",
    ),
    ContactSeed(
        _id("ct-pp-b"),
        _id("c-pied-piper"),
        "Erlich",
        "Bachman",
        "erlich@piedpiper.com",
        "555-0501",
        "Founder",
    ),
    ContactSeed(
        _id("ct-stark-a"), _id("c-stark"), "Tony", "Stark", "tony@stark.com", "555-0600", "CEO"
    ),
    ContactSeed(
        _id("ct-wayne-a"), _id("c-wayne"), "Bruce", "Wayne", "bruce@wayne.com", "555-0700", "CEO"
    ),
    ContactSeed(
        _id("ct-wayne-b"), _id("c-wayne"), "Lucius", "Fox", "lucius@wayne.com", "555-0701", "CTO"
    ),
    ContactSeed(
        _id("ct-cyber-a"),
        _id("c-cyberdyne"),
        "Miles",
        "Dyson",
        "miles@cyberdyne.com",
        "555-0800",
        "Lead Engineer",
    ),
    ContactSeed(
        _id("ct-initech-a"),
        _id("c-initech-1"),
        "Bill",
        "Lumbergh",
        "bill@initech.com",
        "555-0900",
        "VP",
    ),
]

DEALS: list[DealSeed] = [
    DealSeed(
        _id("d-1"),
        "Stark x Wayne Joint Venture",
        "negotiation",
        "5000000.00",
        "USD",
        [_id("ct-stark-a"), _id("ct-wayne-a")],
    ),
    DealSeed(
        _id("d-2"),
        "Hooli Acquisition Talks",
        "qualified",
        "1200000.00",
        "USD",
        [_id("ct-hooli-a"), _id("ct-pp-a")],
    ),
    DealSeed(
        _id("d-3"),
        "Acme Bulk Order",
        "won",
        "75000.00",
        "USD",
        [_id("ct-acme1-a")],
    ),
    DealSeed(
        _id("d-4"),
        "Cyberdyne Research Grant",
        "lost",
        "250000.00",
        "USD",
        [_id("ct-cyber-a")],
    ),
    DealSeed(
        _id("d-5"),
        "Pied Piper Series B",
        "proposal",
        "30000000.00",
        "USD",
        [_id("ct-pp-a"), _id("ct-pp-b")],
    ),
    DealSeed(
        _id("d-6"),
        "Globex Software License",
        "prospect",
        "120000.00",
        "USD",
        [_id("ct-globex1-a")],
    ),
]
