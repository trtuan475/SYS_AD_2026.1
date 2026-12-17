"""Test U4: xem, sửa hồ sơ, đổi ảnh đại diện (docs/design/test-cases.md)."""

from pathlib import Path

import pytest

from app.config import settings
from tests.helpers import login_as

ME = "/api/v1/users/me"
AVATAR = "/api/v1/users/me/avatar"

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 100
WEBP = b"RIFF\x00\x00\x00\x00WEBPVP8 " + b"\x00" * 100
EXE = b"MZ\x90\x00" + b"\x00" * 100


def user_row(conn, username: str) -> dict:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT user_id, full_name, phone_number, shipping_address, avatar, email, role, updated_at "
            "FROM user WHERE username = %s",
            (username,),
        )
        return cur.fetchone()


def avatar_file(url: str) -> Path:
    return Path(settings.upload_dir) / url.removeprefix("/uploads/")


# ---- PUT /users/me ----


def test_update_profile(db_client, db_conn):
    """TC-U4-01: lưu được, updated_at đổi."""
    with db_conn.cursor() as cur:
        cur.execute("UPDATE user SET updated_at = '2026-01-01 00:00:00' WHERE username = 'customer1'")
    login_as(db_client, "CUSTOMER")

    res = db_client.put(
        ME,
        json={"fullName": "  Nguyễn Văn A ", "phoneNumber": "0912345678", "shippingAddress": "1 Đại Cồ Việt, Hà Nội"},
    )
    assert res.status_code == 200, res.text
    user = res.json()["user"]
    assert (user["fullName"], user["phoneNumber"], user["shippingAddress"]) == (
        "Nguyễn Văn A",
        "0912345678",
        "1 Đại Cồ Việt, Hà Nội",
    )
    row = user_row(db_conn, "customer1")
    assert row["full_name"] == "Nguyễn Văn A"
    assert row["updated_at"].year == 2026 and row["updated_at"].month == 12


def test_update_profile_clears_optional_fields(db_client, db_conn):
    login_as(db_client, "CUSTOMER")
    res = db_client.put(ME, json={"fullName": "Khách Một", "phoneNumber": "", "shippingAddress": None})
    assert res.status_code == 200
    row = user_row(db_conn, "customer1")
    assert (row["phone_number"], row["shipping_address"]) == (None, None)


@pytest.mark.parametrize("phone", ["+84912345678", "0123456789"])
def test_update_profile_accepts_phone_formats(db_client, phone):
    login_as(db_client, "CUSTOMER")
    assert db_client.put(ME, json={"fullName": "Khách Một", "phoneNumber": phone}).status_code == 200


def test_update_profile_rejects_invalid_data(db_client, db_conn):
    """TC-U4-02: server tự kiểm tra; DB không đổi."""
    login_as(db_client, "CUSTOMER")
    before = user_row(db_conn, "customer1")
    res = db_client.put(ME, json={"fullName": "A", "phoneNumber": "12345", "shippingAddress": "x" * 501})
    assert res.status_code == 400
    assert set(res.json()["error"]["details"]) == {"fullName", "phoneNumber", "shippingAddress"}
    assert user_row(db_conn, "customer1") == before


def test_update_profile_ignores_identity_fields(db_client, db_conn):
    """TC-U4-05: không sửa được email, role, hay hồ sơ người khác."""
    other = user_row(db_conn, "staff1")
    login_as(db_client, "CUSTOMER")
    res = db_client.put(
        ME,
        json={"fullName": "Test", "userId": other["user_id"], "email": "x@x.vn", "role": "ADMIN", "status": "INACTIVE"},
    )
    assert res.status_code == 200
    mine = user_row(db_conn, "customer1")
    assert (mine["full_name"], mine["email"], mine["role"]) == ("Test", "customer1@test.vn", "CUSTOMER")
    assert user_row(db_conn, "staff1") == other


def test_update_profile_requires_login(db_client):
    res = db_client.put(ME, json={"fullName": "Khách"})
    assert res.status_code == 401


# ---- POST /users/me/avatar ----


@pytest.mark.parametrize(("content", "ext"), [(PNG, "png"), (JPG, "jpg"), (WEBP, "webp")])
def test_upload_avatar(db_client, db_conn, content, ext):
    """TC-U4-03: lưu file tên ngẫu nhiên, user.avatar trỏ tới file mới, tải lại được qua /uploads."""
    login_as(db_client, "CUSTOMER")
    res = db_client.post(AVATAR, files={"avatar": ("anh-cua-toi.bin", content, "application/octet-stream")})
    assert res.status_code == 200, res.text
    url = res.json()["user"]["avatar"]
    assert url.startswith("/uploads/avatars/") and url.endswith(f".{ext}")
    assert "anh-cua-toi" not in url
    assert user_row(db_conn, "customer1")["avatar"] == url
    assert avatar_file(url).read_bytes() == content
    assert db_client.get(url).content == content


def test_upload_avatar_replaces_old_file(db_client):
    login_as(db_client, "CUSTOMER")
    first = db_client.post(AVATAR, files={"avatar": ("a.png", PNG, "image/png")}).json()["user"]["avatar"]
    second = db_client.post(AVATAR, files={"avatar": ("b.jpg", JPG, "image/jpeg")}).json()["user"]["avatar"]
    assert first != second
    assert not avatar_file(first).exists()
    assert avatar_file(second).exists()


@pytest.mark.parametrize(
    ("content", "code"),
    [
        (EXE, "INVALID_FILE_TYPE"),  # virus.png thực chất là .exe (TC-U4-04)
        (b"GIF89a" + b"\x00" * 100, "INVALID_FILE_TYPE"),
        (PNG + b"\x00" * (2 * 1024 * 1024), "FILE_TOO_LARGE"),
    ],
)
def test_upload_avatar_rejects_bad_file(db_client, db_conn, content, code):
    """TC-U4-04: báo lỗi, ảnh cũ giữ nguyên."""
    login_as(db_client, "CUSTOMER")
    before = user_row(db_conn, "customer1")["avatar"]
    res = db_client.post(AVATAR, files={"avatar": ("virus.png", content, "image/png")})
    assert res.status_code == 400
    assert res.json()["error"]["code"] == code
    assert user_row(db_conn, "customer1")["avatar"] == before


def test_upload_avatar_requires_file_and_login(db_client):
    assert db_client.post(AVATAR, files={"avatar": ("a.png", PNG, "image/png")}).status_code == 401
    login_as(db_client, "CUSTOMER")
    res = db_client.post(AVATAR)
    assert res.status_code == 400
    assert res.json()["error"]["details"] == {"avatar": "Bắt buộc"}
