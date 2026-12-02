import pytest

from main import create_access_token, protected_resource


def test_create_token_requires_configured_secret(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        create_access_token("user-123")


def test_bearer_scheme_is_case_insensitive(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "x" * 48)
    token = create_access_token("user-123")

    assert protected_resource(token=f"bearer {token}") == "Authenticated subject: user-123"


def test_protected_resource_rejects_token_without_bearer_scheme(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "x" * 48)
    token = create_access_token("user-123")

    with pytest.raises(PermissionError, match="Bearer"):
        protected_resource(token=token)



def test_secret_rejects_whitespace_only_value(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", " " * 64)
    with pytest.raises(RuntimeError, match="must not be blank"):
        create_access_token("user-123")


def test_secret_preserves_existing_whitespace_padded_key(monkeypatch):
    from datetime import UTC, datetime, timedelta

    import jwt

    from main import decode_access_token

    secret = f"  {'x' * 48}  "
    now = datetime.now(UTC)
    # Simulate a token issued before the blank-secret validation change,
    # when surrounding whitespace was part of the signing key.
    token = jwt.encode(
        {
            "sub": "user-123",
            "iat": now,
            "exp": now + timedelta(minutes=30),
        },
        secret,
        algorithm="HS256",
    )
    monkeypatch.setenv("JWT_SECRET_KEY", secret)

    assert decode_access_token(token)["sub"] == "user-123"
