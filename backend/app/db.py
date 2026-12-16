"""Kết nối MySQL bằng PyMySQL (SQL thuần, ADR 001).

Quy ước (docs/design/module-contracts.md):
- Router lấy connection qua dependency `get_conn`; một request dùng một connection.
- Hàm service/model nhận `conn` làm tham số đầu tiên và KHÔNG tự commit, rollback hay đóng.
- Cần nhiều câu SQL cùng thành công hoặc cùng huỷ thì bọc trong `with transaction(conn):`.
- Câu SQL luôn dùng tham số `%s`, không nối chuỗi.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from decimal import ROUND_HALF_UP, Decimal

import pymysql
from pymysql.connections import Connection
from pymysql.cursors import DictCursor

from app.config import settings


def connect() -> Connection:
    """Mở một connection mới. Dòng trả về là dict; giờ lưu theo UTC."""
    return pymysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        database=settings.db_name,
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=True,
        connect_timeout=3,
        init_command="SET time_zone = '+00:00'",
    )


def get_conn() -> Iterator[Connection]:
    """Dependency FastAPI: `conn: Connection = Depends(get_conn)`. Tự đóng khi request xong."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def transaction(conn: Connection) -> Iterator[Connection]:
    """Chạy khối lệnh trong một transaction: lỗi thì rollback, không lỗi thì commit."""
    conn.begin()
    try:
        yield conn
    except BaseException:
        conn.rollback()
        raise
    else:
        conn.commit()


def to_vnd(value: Decimal | int | float | None) -> int:
    """Đổi DECIMAL(12,2) đọc từ DB sang số nguyên VND dùng trong service và API."""
    if value is None:
        return 0
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def ping_db() -> bool:
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 AS ok")
            return cur.fetchone()["ok"] == 1
    finally:
        conn.close()
