from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from mock_crm.config import Settings


def make_engine(settings: Settings) -> Engine:
    is_sqlite = settings.database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    return create_engine(settings.database_url, future=True, connect_args=connect_args)


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine, expire_on_commit=False, class_=Session)


def get_session_dep(session_factory: sessionmaker[Session]):
    """Returns a FastAPI dependency that yields a session per request."""

    def _dep() -> Generator[Session, None, None]:
        with session_factory() as session:
            yield session

    return _dep
