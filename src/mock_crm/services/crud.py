import datetime as dt
from typing import Any, TypeVar

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from mock_crm.models.base import TimestampedBase
from mock_crm.services.pagination import CursorValue

T = TypeVar("T", bound=TimestampedBase)


def _naive_utc(value: dt.datetime) -> dt.datetime:
    """Return a naive UTC datetime (strip timezone only).

    Comparisons against DateTime columns in SQLite use string comparison on
    the stored 'YYYY-MM-DD HH:MM:SS.ffffff' values.  Keeping microseconds
    intact ensures that equality checks work correctly when the column values
    were produced by Python-side defaults (which carry full precision).
    """
    if value.tzinfo is not None:
        return value.astimezone(dt.UTC).replace(tzinfo=None)
    return value


def create_record(session: Session, model: type[T], data: dict[str, Any]) -> T:
    obj = model(**data)
    session.add(obj)
    session.flush()
    return obj


def get_record(
    session: Session, model: type[T], pk: str, *, include_deleted: bool = False
) -> T | None:
    obj = session.get(model, pk)
    if obj is None:
        return None
    if obj.deleted_at is not None and not include_deleted:
        return None
    return obj


def update_record(session: Session, obj: T, data: dict[str, Any]) -> T:
    for k, v in data.items():
        setattr(obj, k, v)
    session.flush()
    return obj


def soft_delete_record(session: Session, obj: T) -> T:
    obj.deleted_at = dt.datetime.now(dt.UTC)
    session.flush()
    return obj


def list_records(
    session: Session,
    model: type[T],
    *,
    limit: int,
    cursor: CursorValue | None,
    updated_since: dt.datetime | None = None,
    include_deleted: bool = False,
) -> tuple[list[T], bool]:
    stmt = select(model).order_by(model.updated_at.asc(), model.id.asc())

    if cursor is not None:
        cursor_ts = _naive_utc(cursor.updated_at)
        stmt = stmt.where(
            or_(
                model.updated_at > cursor_ts,
                and_(model.updated_at == cursor_ts, model.id > cursor.id),
            )
        )

    if updated_since is not None:
        stmt = stmt.where(model.updated_at >= _naive_utc(updated_since))

    if not include_deleted:
        stmt = stmt.where(model.deleted_at.is_(None))

    rows = session.scalars(stmt.limit(limit + 1)).all()
    has_more = len(rows) > limit
    return list(rows[:limit]), has_more
