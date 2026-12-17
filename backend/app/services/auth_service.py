"""Logic xác thực (C1, docs/design/auth-design.md): đăng ký, đăng nhập, đăng xuất, kiểm tra session.

Ứng với C_RegistrationController, C_AuthenticationController, C_SessionController trong báo cáo.
"""

import hashlib
import secrets

import bcrypt
import pymysql
from pymysql.connections import Connection

from app.config import settings
from app.errors import AppError
from app.models import user_model, user_session_model
from app.schemas.auth import LoginRequest, RegisterRequest

BCRYPT_COST = 10

# redirectToRoleDashboard() (auth-design.md mục 5)
ROLE_REDIRECTS = {"CUSTOMER": "/", "STAFF": "/manage/orders", "ADMIN": "/manage/reports"}

# Hash giả để đăng nhập bằng tài khoản không tồn tại vẫn tốn thời gian như bcrypt thật,
# tránh đoán tài khoản có tồn tại qua thời gian phản hồi.
_DUMMY_HASH = bcrypt.hashpw(b"dummy-password", bcrypt.gensalt(BCRYPT_COST))


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(BCRYPT_COST)).decode("ascii")


def verify_password(password: str, password_hash: str | bytes) -> bool:
    hashed = password_hash.encode("ascii") if isinstance(password_hash, str) else password_hash
    return bcrypt.checkpw(password.encode("utf-8"), hashed)


def new_session_token() -> str:
    """Token 32 byte ngẫu nhiên, dạng base64url, gửi trong cookie `sid`."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """SHA-256 hex của token: giá trị lưu ở user_session.session_id."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


# ---- U1: đăng ký ----


def register(conn: Connection, data: RegisterRequest) -> dict:
    """Tạo tài khoản CUSTOMER. Trùng username hoặc email (không phân biệt hoa thường) → 409."""
    if user_model.username_exists(conn, data.username):
        raise AppError(409, "USERNAME_TAKEN", "Username đã được dùng")
    if user_model.email_exists(conn, data.email):
        raise AppError(409, "EMAIL_TAKEN", "Email đã được đăng ký")
    try:
        user_id = user_model.create_customer(conn, data.username, data.email, hash_password(data.password))
    except pymysql.err.IntegrityError as exc:
        # Hai người đăng ký cùng lúc: UNIQUE KEY chặn, báo đúng trường bị trùng
        if "uq_user_email" in str(exc):
            raise AppError(409, "EMAIL_TAKEN", "Email đã được đăng ký") from exc
        raise AppError(409, "USERNAME_TAKEN", "Username đã được dùng") from exc
    return user_model.find_by_id(conn, user_id)


# ---- U2: đăng nhập ----


def login(conn: Connection, data: LoginRequest, old_token: str | None) -> tuple[dict, str]:
    """Kiểm tra tài khoản, tạo session mới. Trả (user, token cho cookie `sid`)."""
    row = user_model.find_for_login(conn, data.identifier)
    if row is None:
        bcrypt.checkpw(data.password.encode("utf-8"), _DUMMY_HASH)
        raise AppError(401, "INVALID_CREDENTIALS", "Sai tên đăng nhập hoặc mật khẩu")
    if not verify_password(data.password, row.pop("password_hash")):
        raise AppError(401, "INVALID_CREDENTIALS", "Sai tên đăng nhập hoặc mật khẩu")
    if row["status"] != "ACTIVE":
        raise AppError(403, "ACCOUNT_INACTIVE", "Tài khoản đã bị khoá")

    if old_token:
        user_session_model.set_status(conn, hash_token(old_token), "INVALIDATED")
    token = new_session_token()
    user_session_model.create(conn, hash_token(token), row["user_id"], settings.session_idle_minutes)
    return row, token


# ---- U3: đăng xuất ----


def logout(conn: Connection, token: str | None) -> None:
    if token:
        user_session_model.set_status(conn, hash_token(token), "INVALIDATED")


# ---- Kiểm tra session cho mọi request (C_SessionController.validateSession) ----

SESSION_OK = "OK"
SESSION_MISSING = "MISSING"
SESSION_EXPIRED = "EXPIRED"


def resolve_session(conn: Connection, token: str | None) -> tuple[dict | None, str]:
    """Trả (thông tin user, trạng thái). Trạng thái: OK, MISSING (không có hoặc đã huỷ), EXPIRED.

    Session hết hạn được đổi sang EXPIRED. Session còn dưới 25 phút (khi hạn là 30) thì gia hạn.
    """
    if not token:
        return None, SESSION_MISSING
    session_id = hash_token(token)
    row = user_session_model.find_with_user(conn, session_id)
    if row is None or row["user_status"] != "ACTIVE":
        return None, SESSION_MISSING
    if row["status"] == "EXPIRED":
        return None, SESSION_EXPIRED
    if row["status"] != "ACTIVE":
        return None, SESSION_MISSING
    if row["expired"]:
        user_session_model.set_status(conn, session_id, "EXPIRED")
        return None, SESSION_EXPIRED

    # Chỉ ghi DB khi đã dùng quá 5 phút kể từ lần gia hạn trước (đỡ ghi DB mỗi request)
    if float(row["minutes_left"]) < settings.session_idle_minutes - 5:
        user_session_model.extend(conn, session_id, settings.session_idle_minutes)
    return {"user_id": row["user_id"], "role": row["role"], "username": row["username"]}, SESSION_OK
