"""Dependency xác thực dùng chung (C1). Cách dùng: docs/design/auth-design.md mục 4.

@router.get("/cart")
def get_cart(user: CurrentUser = Depends(require_role("CUSTOMER"))): ...
"""

from collections.abc import Callable
from dataclasses import dataclass

from fastapi import Cookie, Depends, Response
from pymysql.connections import Connection

from app.config import settings
from app.db import get_conn
from app.errors import AppError
from app.services import auth_service

SESSION_COOKIE = "sid"


@dataclass(frozen=True)
class CurrentUser:
    user_id: int
    role: str  # "CUSTOMER" | "STAFF" | "ADMIN"
    username: str


def set_session_cookie(response: Response, token: str) -> None:
    # Không đặt Max-Age: đóng trình duyệt là mất cookie; hạn thật nằm ở DB (30 phút không hoạt động)
    response.set_cookie(
        SESSION_COOKIE,
        token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE, path="/", httponly=True, samesite="lax", secure=settings.cookie_secure)


def _clear_cookie_header() -> dict[str, str]:
    response = Response()
    clear_session_cookie(response)
    return {"set-cookie": response.headers["set-cookie"]}


def _resolve(conn: Connection, sid: str | None) -> tuple[CurrentUser | None, str]:
    data, state = auth_service.resolve_session(conn, sid)
    return (CurrentUser(**data) if data else None), state


def load_session(
    conn: Connection = Depends(get_conn),
    sid: str | None = Cookie(default=None),
) -> CurrentUser | None:
    """Không chặn request: có session hợp lệ thì trả CurrentUser, không có hoặc hết hạn thì None (Guest)."""
    user, _state = _resolve(conn, sid)
    return user


def require_auth(
    conn: Connection = Depends(get_conn),
    sid: str | None = Cookie(default=None),
) -> CurrentUser:
    """Bắt buộc đăng nhập: thiếu hoặc đã huỷ → 401 UNAUTHENTICATED; hết hạn → 401 SESSION_EXPIRED."""
    user, state = _resolve(conn, sid)
    if state == auth_service.SESSION_EXPIRED:
        raise AppError(
            401,
            "SESSION_EXPIRED",
            "Phiên đăng nhập đã hết hạn",
            headers=_clear_cookie_header(),
        )
    if user is None:
        raise AppError(401, "UNAUTHENTICATED", "Yêu cầu đăng nhập hoặc session không còn hợp lệ")
    return user


def require_role(*roles: str) -> Callable[..., CurrentUser]:
    """Bắt buộc đăng nhập và đúng role. Đã gồm require_auth. Sai role → 403 FORBIDDEN."""
    allowed = set(roles)

    def dependency(user: CurrentUser = Depends(require_auth)) -> CurrentUser:
        if user.role not in allowed:
            raise AppError(403, "FORBIDDEN", "Bạn không có quyền thực hiện thao tác này")
        return user

    return dependency
