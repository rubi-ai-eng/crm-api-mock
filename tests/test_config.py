from mock_crm.config import Settings, get_settings


def test_settings_defaults(monkeypatch):
    monkeypatch.setenv("MOCK_API_KEY", "k")
    monkeypatch.setenv("ADMIN_TOKEN", "a")
    # conftest sets these via setdefault; remove them to test true defaults
    monkeypatch.delenv("RATE_LIMIT_PROBABILITY", raising=False)
    monkeypatch.delenv("ERROR_5XX_PROBABILITY", raising=False)
    s = Settings()
    assert s.mock_api_key == "k"
    assert s.admin_token == "a"
    assert s.database_url == "sqlite:////data/mock.db"
    assert s.rate_limit_probability == 0.05
    assert s.error_5xx_probability == 0.02
    assert s.random_seed == 42
    assert s.chaos_exempt_paths == ["/admin", "/docs", "/openapi.json"]
    assert s.port == 8000


def test_settings_overrides(monkeypatch):
    monkeypatch.setenv("MOCK_API_KEY", "k")
    monkeypatch.setenv("ADMIN_TOKEN", "a")
    monkeypatch.setenv("RATE_LIMIT_PROBABILITY", "0.5")
    monkeypatch.setenv("CHAOS_EXEMPT_PATHS", "/foo,/bar")
    s = Settings()
    assert s.rate_limit_probability == 0.5
    assert s.chaos_exempt_paths == ["/foo", "/bar"]


def test_chaos_exempt_paths_empty_string(monkeypatch):
    monkeypatch.setenv("MOCK_API_KEY", "k")
    monkeypatch.setenv("ADMIN_TOKEN", "a")
    monkeypatch.setenv("CHAOS_EXEMPT_PATHS", "")
    s = Settings()
    assert s.chaos_exempt_paths == []


def test_get_settings_returns_settings_instance(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("MOCK_API_KEY", "k")
    monkeypatch.setenv("ADMIN_TOKEN", "a")
    s = get_settings()
    assert isinstance(s, Settings)
    assert s.mock_api_key == "k"


def test_get_settings_caches(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("MOCK_API_KEY", "k")
    monkeypatch.setenv("ADMIN_TOKEN", "a")
    s1 = get_settings()
    s2 = get_settings()
    assert s1 is s2
