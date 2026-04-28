from sqlalchemy import create_engine
from sqlalchemy.orm import MappedColumn, Session, sessionmaker

from mock_crm.models.base import Base, TimestampedBase


def test_base_model_has_audit_columns():
    # TimestampedBase is abstract so __table__ is not created; inspect declared columns instead
    cols = {k for k, v in TimestampedBase.__dict__.items() if isinstance(v, MappedColumn)}
    assert {"id", "created_at", "updated_at", "deleted_at"}.issubset(cols)


def test_engine_creates_schema(tmp_path):
    db_url = f"sqlite:///{tmp_path / 'test.db'}"
    engine = create_engine(db_url, future=True)
    Base.metadata.create_all(engine)
    Session_ = sessionmaker(engine)
    with Session_() as s:
        # smoke: can open session
        assert isinstance(s, Session)
