"""Auth (U1–U3): /auth/register, /auth/login, /auth/logout. Phụ trách: Trần Quốc Tuấn."""

from fastapi import APIRouter, Cookie, Depends, Response, status
from pymysql.connections import Connection

from app.db import get_conn, transaction
from app.dependencies.auth import clear_session_cookie, set_session_cookie
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest, UserResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def register(body: RegisterRequest, conn: Connection = Depends(get_conn)):
    """U1. Tài khoản mới luôn là CUSTOMER; đăng ký xong không tự đăng nhập."""
    with transaction(conn):
        user = auth_service.register(conn, body)
    return {"user": user}


@router.post("/login", response_model=LoginResponse)
def login(
    body: LoginRequest,
    response: Response,
    conn: Connection = Depends(get_conn),
    sid: str | None = Cookie(default=None),
):
    """U2. Đăng nhập bằng username hoặc email; huỷ session cũ nếu có cookie `sid`."""
    with transaction(conn):
        user, token = auth_service.login(conn, body, sid)
    set_session_cookie(response, token)
    return {"user": user, "redirect_to": auth_service.ROLE_REDIRECTS[user["role"]]}


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response, conn: Connection = Depends(get_conn), sid: str | None = Cookie(default=None)):
    """U3. Luôn trả 204, kể cả khi không có session."""
    auth_service.logout(conn, sid)
    clear_session_cookie(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
