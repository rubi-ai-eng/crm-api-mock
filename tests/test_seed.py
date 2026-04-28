from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from mock_crm.models.base import Base
from mock_crm.models.company import Company
from mock_crm.seed.loader import load_seed


def _session(tmp_path):
    import os
    os.makedirs(tmp_path, exist_ok=True)
    engine = create_engine(f"sqlite:///{tmp_path}/s.db", future=True)
    Base.metadata.create_all(engine)
    return sessionmaker(engine)()


def test_seed_loads_planted_groups(tmp_path):
    s = _session(tmp_path)
    load_seed(s)
    s.commit()

    names = {c.name for c in s.query(Company).all()}
    # ACME ambiguity
    assert "ACME Corporation, Inc." in names
    assert "Acme Corp." in names
    assert "ACME Industries LLC" in names
    # Globex cluster
    assert "Globex Corporation" in names
    assert "Globex Corp" in names
    assert "Globex" in names
    # Initech distinctness
    assert "Initech" in names
    assert "Initech Software" in names
    # Clean baseline
    assert "Hooli" in names
    assert "Pied Piper" in names


def test_seed_is_deterministic_uuids(tmp_path):
    s1 = _session(tmp_path / "a")
    s2 = _session(tmp_path / "b")
    load_seed(s1)
    s1.commit()
    load_seed(s2)
    s2.commit()
    ids1 = sorted(c.id for c in s1.query(Company).all())
    ids2 = sorted(c.id for c in s2.query(Company).all())
    assert ids1 == ids2


def test_seed_idempotent_no_duplicates(tmp_path):
    s = _session(tmp_path)
    load_seed(s)
    s.commit()
    n1 = s.query(Company).count()
    load_seed(s)
    s.commit()
    n2 = s.query(Company).count()
    assert n1 == n2
