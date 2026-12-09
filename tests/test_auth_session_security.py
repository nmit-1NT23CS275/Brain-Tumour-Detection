import pytest

from authentication.auth import _auth_session_secret


def test_auth_session_secret_requires_configuration_in_production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("AUTH_SESSION_SECRET", raising=False)

    with pytest.raises(RuntimeError, match="AUTH_SESSION_SECRET"):
        _auth_session_secret()


def test_auth_session_secret_uses_configured_value(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("AUTH_SESSION_SECRET", "configured-test-secret")

    assert _auth_session_secret() == b"configured-test-secret"
