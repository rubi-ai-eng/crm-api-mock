import datetime as dt

import pytest

from mock_crm.services.pagination import CursorValue, decode_cursor, encode_cursor


def test_round_trip():
    v = CursorValue(updated_at=dt.datetime(2026, 4, 27, 12, 0, 0), id="abc")
    s = encode_cursor(v)
    v2 = decode_cursor(s)
    assert v == v2


def test_decode_invalid_cursor():
    with pytest.raises(ValueError):
        decode_cursor("not-base64!!!")


def test_decode_empty_returns_none():
    assert decode_cursor(None) is None
    assert decode_cursor("") is None


def test_decode_malformed_payload():
    import base64

    raw = base64.urlsafe_b64encode(b'{"not": "valid"}').decode()
    with pytest.raises(ValueError):
        decode_cursor(raw)
