from contextlib import closing
from dataclasses import replace

import httpx
import pytest
from fastapi.testclient import TestClient

from tests.conftest import SessionClient
from verifair import db, limits
from verifair.config import load_settings
from verifair.limits import FailureLimiter

BAD = {"Authorization": "Bearer vf_nobody.secret"}


def test_limiter_blocks_after_the_limit_and_per_client(monkeypatch):
    now = [100.0]
    monkeypatch.setattr(limits.time, "monotonic", lambda: now[0])
    limiter = FailureLimiter(2)
    limiter.record("a")
    limiter.record("a")
    assert limiter.retry_after("a") == 60
    assert limiter.retry_after("b") is None
    now[0] += 59
    assert limiter.retry_after("a") == 1
    now[0] += 1
    assert limiter.retry_after("a") is None
    assert limiter._events == {}


def test_limiter_with_limit_zero_never_blocks():
    limiter = FailureLimiter(0)
    for _ in range(100):
        assert limiter.hit("a") is None


def test_limiter_keeps_a_bounded_number_of_clients(monkeypatch):
    monkeypatch.setattr(limits, "MAX_CLIENTS", 3)
    limiter = FailureLimiter(5)
    for n in range(10):
        limiter.record(str(n))
    assert len(limiter._events) == 3


def _shared(settings, make_app, **extra):
    return TestClient(make_app(replace(settings, **extra)))


def test_bad_tokens_get_429_with_retry_after_before_the_database(
    shared_settings, make_app, monkeypatch
):
    client = _shared(shared_settings, make_app, auth_failure_limit=3)
    for _ in range(3):
        assert client.get("/api/skill", headers=BAD).status_code == 401
    lookups = []
    monkeypatch.setattr(
        "verifair.db.authenticate_token", lambda *a, **k: lookups.append(a) or (None, "unknown")
    )
    r = client.get("/api/skill", headers=BAD)
    assert r.status_code == 429
    assert r.json() == {"detail": "Too many invalid tokens from this address. Try again later."}
    assert 1 <= int(r.headers["Retry-After"]) <= 60
    assert lookups == []


def test_valid_tokens_do_not_use_up_the_budget(shared_settings, make_app):
    client = _shared(shared_settings, make_app, auth_failure_limit=2)
    with closing(db.connect(shared_settings.database_url)) as conn:
        token, _ = db.create_token(conn, owner_id="admin@example.com", label="a")
    good = {"Authorization": f"Bearer {token}"}
    for _ in range(10):
        assert client.get("/api/skill", headers=good).status_code == 200
    assert client.get("/api/skill", headers=BAD).status_code == 401


def test_callback_calls_get_429_before_the_provider_is_called(shared_settings, make_app, provider):
    app = make_app(replace(shared_settings, callback_limit=2))
    app.state.oidc_transport = httpx.MockTransport(provider.handler)
    client = SessionClient(app, headers={"Sec-Fetch-Site": "same-origin"})
    for _ in range(2):
        params = provider.authorize(client)
        assert (
            client.get("/auth/callback", params=params, follow_redirects=False).status_code == 303
        )
    calls = len(provider.calls)
    r = client.get("/auth/callback", params={"code": "x", "state": "y"})
    assert r.status_code == 429
    assert 1 <= int(r.headers["Retry-After"]) <= 60
    assert "Too many sign-in attempts" in r.text
    assert len(provider.calls) == calls


def test_limits_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("VERIFAIR_API_TOKEN", "t")
    assert (
        (s := load_settings()).auth_failure_limit,
        s.callback_limit,
        s.image_quota_count,
        s.image_quota_mb,
    ) == (20, 20, 200, 200)
    for name, value in (
        ("VERIFAIR_AUTH_FAILURE_LIMIT", "5"),
        ("VERIFAIR_CALLBACK_LIMIT", "6"),
        ("VERIFAIR_IMAGE_QUOTA_COUNT", "7"),
        ("VERIFAIR_IMAGE_QUOTA_MB", "0"),
    ):
        monkeypatch.setenv(name, value)
    s = load_settings()
    assert (s.auth_failure_limit, s.callback_limit, s.image_quota_count, s.image_quota_mb) == (
        5,
        6,
        7,
        0,
    )


@pytest.mark.parametrize("value", ["ten", "-1", "2.5"])
def test_bad_limit_is_a_clear_error(monkeypatch, value):
    monkeypatch.setenv("VERIFAIR_API_TOKEN", "t")
    monkeypatch.setenv("VERIFAIR_IMAGE_QUOTA_COUNT", value)
    with pytest.raises(RuntimeError, match="VERIFAIR_IMAGE_QUOTA_COUNT must be a whole number"):
        load_settings()
