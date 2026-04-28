import base64
import datetime as dt
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class CursorValue:
    updated_at: dt.datetime
    id: str


def encode_cursor(value: CursorValue) -> str:
    payload = json.dumps({"u": value.updated_at.isoformat(), "i": value.id})
    return base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=")


def decode_cursor(s: str | None) -> CursorValue | None:
    if not s:
        return None
    try:
        padded = s + "=" * (-len(s) % 4)
        raw = base64.urlsafe_b64decode(padded.encode())
        obj = json.loads(raw)
        return CursorValue(
            updated_at=dt.datetime.fromisoformat(obj["u"]),
            id=str(obj["i"]),
        )
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid cursor: {s!r}") from exc
