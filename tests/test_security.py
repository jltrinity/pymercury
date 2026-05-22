from app.shared.security import admin_credentials_are_valid
from app.shared.passwords import encode_password, verify_password


def test_admin_credentials_use_environment_values(monkeypatch) -> None:
    monkeypatch.setenv("ADMIN_USERNAME", "superadmin")
    monkeypatch.setenv("ADMIN_PASSWORD_HASH", encode_password("secret"))

    assert admin_credentials_are_valid("superadmin", "secret") is True
    assert admin_credentials_are_valid("superadmin", "wrong") is False


def test_encoded_password_can_be_verified() -> None:
    encoded_password = encode_password("secret")

    assert verify_password("secret", encoded_password) is True
    assert verify_password("wrong", encoded_password) is False
