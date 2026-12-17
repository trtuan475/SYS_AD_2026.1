"""Test U1–U3 (docs/design/test-cases.md) và dependency xác thực (C1)."""

import re

import pytest
from fastapi.testclient import TestClient

from app.dependencies.auth import CurrentUser, require_role
from app.errors import AppError
from app.services.auth_service import hash_token
from tests.helpers import SEED_PASSWORD, login_as

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
LOGOUT = "/api/v1/auth/logout"
ME = "/api/v1/users/me"


def query_one(conn, sql: str, params: tuple = ()) -> dict | None:
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def session_row(conn, token: str) -> dict:
    return query_one(
        conn,
        "SELECT status, TIMESTAMPDIFF(SECOND, NOW(), expiry_time) AS seconds_left "
        "FROM user_session WHERE session_id = %s",
        (hash_token(token),),
    )


def set_expiry_minutes(conn, token: str, minutes: int) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE user_session SET expiry_time = NOW() + INTERVAL %s MINUTE WHERE session_id = %s",
            (minutes, hash_token(token)),
        )


# ---- U1: đăng ký ----


def test_register_creates_customer_with_bcrypt_hash(db_client, db_conn):
    """TC-U1-01, TC-U1-07."""
    res = db_client.post(
        REGISTER,
        json={
            "username": "newuser01",
            "email": "New@Test.vn",
            "password": "Abc12345",
            "role": "ADMIN",
            "status": "INACTIVE",
        },
    )
    assert res.status_code == 201, res.text
    user = res.json()["user"]
    assert user["username"] == "newuser01"
    assert user["email"] == "new@test.vn"
    assert (user["role"], user["status"]) == ("CUSTOMER", "ACTIVE")
    assert "passwordHash" not in user and "password" not in user
    assert user["createdAt"].endswith("Z")

    row = query_one(db_conn, "SELECT password_hash FROM user WHERE username = 'newuser01'")
    assert row["password_hash"].startswith("$2b$10$")
    assert "Abc12345" not in row["password_hash"]
    # Đăng ký không tự đăng nhập
    assert "sid" not in res.cookies


@pytest.mark.parametrize(
    ("body", "code"),
    [
        ({"username": "brandnew", "email": "Customer1@Test.VN"}, "EMAIL_TAKEN"),  # TC-U1-02
        ({"username": "customer1", "email": "another@test.vn"}, "USERNAME_TAKEN"),  # TC-U1-03
        ({"username": "CUSTOMER1", "email": "another@test.vn"}, "USERNAME_TAKEN"),
    ],
)
def test_register_duplicate_returns_409(db_client, body, code):
    res = db_client.post(REGISTER, json={**body, "password": "Abc12345"})
    assert res.status_code == 409
    assert res.json()["error"]["code"] == code


def test_register_validates_on_server(db_client):
    """TC-U1-06: server tự kiểm tra, details theo từng trường."""
    res = db_client.post(REGISTER, json={"username": "a b", "email": "abc", "password": "123"})
    assert res.status_code == 400
    error = res.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert set(error["details"]) == {"username", "email", "password"}
    assert "chữ hoa" in error["details"]["password"]


@pytest.mark.parametrize("password", ["abcdefgh", "Abc1234", "ABCDEFG1", "Abcdefgh", "A1" + "a" * 71])
def test_register_rejects_weak_password(db_client, password):
    res = db_client.post(REGISTER, json={"username": "weakpw", "email": "weak@test.vn", "password": password})
    assert res.status_code == 400
    assert "password" in res.json()["error"]["details"]


# ---- U2: đăng nhập ----


def test_login_with_email_sets_secure_cookie_and_session(db_client, db_conn):
    """TC-U2-01, TC-U2-08."""
    res = db_client.post(LOGIN, json={"identifier": "customer1@test.vn", "password": SEED_PASSWORD})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["redirectTo"] == "/"
    assert body["user"]["username"] == "customer1"
    assert "passwordHash" not in body["user"]

    set_cookie = res.headers["set-cookie"]
    assert set_cookie.startswith("sid=")
    assert "HttpOnly" in set_cookie and "SameSite=lax" in set_cookie and "Path=/" in set_cookie
    assert "Max-Age" not in set_cookie

    token = res.cookies["sid"]
    row = session_row(db_conn, token)
    assert row["status"] == "ACTIVE"
    assert 29 * 60 <= row["seconds_left"] <= 30 * 60
    # DB chỉ lưu SHA-256 hex, khác token trong cookie
    assert re.fullmatch(r"[0-9a-f]{64}", hash_token(token))
    assert query_one(db_conn, "SELECT 1 AS x FROM user_session WHERE session_id = %s", (token,)) is None


@pytest.mark.parametrize(("username", "redirect"), [("staff1", "/manage/orders"), ("admin1", "/manage/reports")])
def test_login_redirects_by_role(db_client, username, redirect):
    """TC-U2-02."""
    res = db_client.post(LOGIN, json={"identifier": username, "password": SEED_PASSWORD})
    assert res.status_code == 200
    assert res.json()["redirectTo"] == redirect


def test_login_wrong_password_and_unknown_user_look_the_same(db_client, db_conn):
    """TC-U2-03: không lộ tài khoản có tồn tại hay không; không tạo session."""
    before = query_one(db_conn, "SELECT COUNT(*) AS n FROM user_session")["n"]
    wrong = db_client.post(LOGIN, json={"identifier": "customer1", "password": "Wrong123"})
    unknown = db_client.post(LOGIN, json={"identifier": "khongtontai", "password": "Abc12345"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()
    assert wrong.json()["error"]["code"] == "INVALID_CREDENTIALS"
    assert query_one(db_conn, "SELECT COUNT(*) AS n FROM user_session")["n"] == before


def test_login_inactive_account_returns_403_without_session(db_client, db_conn):
    """TC-U2-04: chỉ báo bị khoá khi đúng mật khẩu."""
    before = query_one(db_conn, "SELECT COUNT(*) AS n FROM user_session")["n"]
    res = db_client.post(LOGIN, json={"identifier": "customer2", "password": SEED_PASSWORD})
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "ACCOUNT_INACTIVE"
    wrong = db_client.post(LOGIN, json={"identifier": "customer2", "password": "Wrong123"})
    assert wrong.json()["error"]["code"] == "INVALID_CREDENTIALS"
    assert query_one(db_conn, "SELECT COUNT(*) AS n FROM user_session")["n"] == before


def test_login_blank_identifier_returns_400(db_client):
    """TC-U2-05 (phía server)."""
    res = db_client.post(LOGIN, json={"identifier": "   ", "password": ""})
    assert res.status_code == 400
    assert set(res.json()["error"]["details"]) == {"identifier", "password"}


def test_login_again_invalidates_previous_session(db_client, db_conn):
    login_as(db_client, "CUSTOMER")
    old_token = db_client.cookies["sid"]
    login_as(db_client, "CUSTOMER")
    new_token = db_client.cookies["sid"]
    assert new_token != old_token
    assert session_row(db_conn, old_token)["status"] == "INVALIDATED"
    assert session_row(db_conn, new_token)["status"] == "ACTIVE"


# ---- Session: hết hạn, gia hạn ----


def test_me_requires_login(db_client):
    """TC-U4-06 (API)."""
    res = db_client.get(ME)
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHENTICATED"


def test_me_returns_current_user(db_client):
    login_as(db_client, "STAFF")
    res = db_client.get(ME)
    assert res.status_code == 200
    assert res.json()["user"]["username"] == "staff1"
    assert "passwordHash" not in res.json()["user"]


def test_expired_session_returns_session_expired(db_client, db_conn):
    """TC-U2-09: hết hạn → 401 SESSION_EXPIRED, session EXPIRED, cookie bị xoá."""
    login_as(db_client, "CUSTOMER")
    token = db_client.cookies["sid"]
    set_expiry_minutes(db_conn, token, -1)

    res = db_client.get(ME)
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "SESSION_EXPIRED"
    assert 'sid=""' in res.headers["set-cookie"] and "Max-Age=0" in res.headers["set-cookie"]
    assert session_row(db_conn, token)["status"] == "EXPIRED"


def test_active_session_is_extended(db_client, db_conn):
    """TC-U2-10: hoạt động thì hạn được đẩy lùi về 30 phút."""
    login_as(db_client, "CUSTOMER")
    token = db_client.cookies["sid"]
    set_expiry_minutes(db_conn, token, 10)

    assert db_client.get(ME).status_code == 200
    assert session_row(db_conn, token)["seconds_left"] >= 29 * 60


def test_locked_account_session_stops_working(db_client, db_conn):
    login_as(db_client, "CUSTOMER")
    with db_conn.cursor() as cur:
        cur.execute("UPDATE user SET status = 'INACTIVE' WHERE username = 'customer1'")
    assert db_client.get(ME).status_code == 401


# ---- U3: đăng xuất ----


def test_logout_invalidates_session_and_old_cookie(db_client, db_conn):
    """TC-U3-01, TC-U3-03."""
    login_as(db_client, "CUSTOMER")
    token = db_client.cookies["sid"]

    res = db_client.post(LOGOUT)
    assert res.status_code == 204
    assert "Max-Age=0" in res.headers["set-cookie"]
    assert session_row(db_conn, token)["status"] == "INVALIDATED"

    # Dùng lại cookie cũ (như chép bằng curl)
    db_client.cookies.set("sid", token)
    res = db_client.get(ME)
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHENTICATED"


def test_logout_only_affects_one_device(db_client, db_conn):
    """TC-U3-04: hai trình duyệt (hai client riêng), đăng xuất ở A thì B vẫn dùng được."""
    browser_b = TestClient(db_client.app)
    login_as(db_client, "CUSTOMER")
    login_as(browser_b, "CUSTOMER")
    token_a = db_client.cookies["sid"]

    assert db_client.post(LOGOUT).status_code == 204
    assert session_row(db_conn, token_a)["status"] == "INVALIDATED"
    assert browser_b.get(ME).status_code == 200


def test_logout_without_session_returns_204(db_client):
    """TC-U3-06."""
    assert db_client.post(LOGOUT).status_code == 204


# ---- require_role ----


def test_require_role_allows_and_forbids():
    staff = CurrentUser(user_id=2, role="STAFF", username="staff1")
    assert require_role("STAFF", "ADMIN")(staff) == staff
    with pytest.raises(AppError) as exc:
        require_role("ADMIN")(staff)
    assert (exc.value.status, exc.value.code) == (403, "FORBIDDEN")
