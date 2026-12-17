"""M_User: câu SQL của bảng `user` (migration 001)."""

from datetime import UTC, datetime

from pymysql.connections import Connection

# Cột trả ra ngoài. KHÔNG có password_hash: hàm nào cần hash thì tự SELECT riêng.
_PUBLIC_COLUMNS = (
    "user_id, username, email, full_name, phone_number, shipping_address, avatar, role, status, created_at"
)


def _to_public(row: dict | None) -> dict | None:
    if row is None:
        return None
    row = dict(row)
    if isinstance(row.get("created_at"), datetime):
        # DB lưu UTC không kèm múi giờ; gắn UTC để API trả ISO 8601 có "Z"
        row["created_at"] = row["created_at"].replace(tzinfo=UTC)
    return row


def find_by_id(conn: Connection, user_id: int) -> dict | None:
    with conn.cursor() as cur:
        cur.execute(f"SELECT {_PUBLIC_COLUMNS} FROM user WHERE user_id = %s", (user_id,))
        return _to_public(cur.fetchone())


def find_for_login(conn: Connection, identifier: str) -> dict | None:
    """Tìm theo username hoặc email (không phân biệt hoa thường nhờ collation). Có password_hash."""
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT {_PUBLIC_COLUMNS}, password_hash FROM user WHERE username = %s OR email = %s LIMIT 1",
            (identifier, identifier),
        )
        return _to_public(cur.fetchone())


def username_exists(conn: Connection, username: str) -> bool:
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM user WHERE username = %s", (username,))
        return cur.fetchone() is not None


def email_exists(conn: Connection, email: str) -> bool:
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM user WHERE email = %s", (email,))
        return cur.fetchone() is not None


def update_profile(
    conn: Connection, user_id: int, full_name: str, phone_number: str | None, shipping_address: str | None
) -> None:
    """M_User.updateUser() cho form hồ sơ: chỉ ghi họ tên, số điện thoại, địa chỉ."""
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE user SET full_name = %s, phone_number = %s, shipping_address = %s WHERE user_id = %s",
            (full_name, phone_number, shipping_address, user_id),
        )


def update_avatar(conn: Connection, user_id: int, avatar: str) -> None:
    with conn.cursor() as cur:
        cur.execute("UPDATE user SET avatar = %s WHERE user_id = %s", (avatar, user_id))


def create_customer(conn: Connection, username: str, email: str, password_hash: str) -> int:
    """Tạo tài khoản CUSTOMER, ACTIVE (U1). Trả user_id."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO user (username, email, password_hash, role, status) VALUES (%s, %s, %s, 'CUSTOMER', 'ACTIVE')",
            (username, email, password_hash),
        )
        return cur.lastrowid
