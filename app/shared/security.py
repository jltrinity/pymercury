import os
import secrets
from typing import Any

from itsdangerous import BadSignature, URLSafeSerializer
from starlette.requests import Request
from starlette.responses import Response

from app.shared.passwords import verify_password
from app.shared.config import settings

SESSION_COOKIE = "pymercury_admin"


def _serializer() -> URLSafeSerializer:
    secret_key = os.getenv("SECRET_KEY", settings.secret_key)
    return URLSafeSerializer(secret_key, salt="admin-session")


def admin_credentials_are_valid(username: str, password: str) -> bool:
    expected_username = os.getenv("ADMIN_USERNAME", settings.admin_username)
    expected_password_hash = os.getenv("ADMIN_PASSWORD_HASH", settings.admin_password_hash)
    return secrets.compare_digest(username, expected_username) and verify_password(
        password, expected_password_hash
    )


def login_admin(response: Response, username: str) -> None:
    token = _serializer().dumps({"username": username})
    response.set_cookie(
        SESSION_COOKIE,
        token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 8,
    )


def logout_admin(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE)


def get_admin_session(request: Request) -> dict[str, Any] | None:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    try:
        data = _serializer().loads(token)
    except BadSignature:
        return None
    if not isinstance(data, dict) or "username" not in data:
        return None
    return data
