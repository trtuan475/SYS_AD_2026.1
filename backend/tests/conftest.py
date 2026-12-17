"""Fixture dùng chung cho test.

- `client`: gọi API không cần DB (health, lỗi...).
- `db_conn`: connection tới MySQL đang chạy (Docker hoặc máy). Mọi thay đổi trong test được
  ROLLBACK khi test xong, nên DB dev không bị bẩn. Không kết nối được thì test bị bỏ qua (skip);
  trên CI đặt REQUIRE_DB=1 để báo lỗi thay vì bỏ qua.
- `db_client`: như `client` nhưng mọi request dùng chung `db_conn`, nên test thấy được dữ liệu
  API vừa ghi và tất cả được rollback sau test. Đăng nhập: `login_as(db_client, "CUSTOMER")`
  trong tests/helpers.py.
"""

import os
import tempfile

os.environ.setdefault("RUN_SCHEDULER", "false")
# Ảnh upload trong test ghi vào thư mục tạm, không lẫn vào backend/uploads
os.environ.setdefault("UPLOAD_DIR", tempfile.mkdtemp(prefix="test-uploads-"))

from collections.abc import Iterator  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from pymysql.connections import Connection  # noqa: E402

from app.db import connect, get_conn  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def db_conn() -> Iterator[Connection]:
    try:
        conn = connect()
    except Exception as exc:
        if os.getenv("REQUIRE_DB") == "1":
            raise
        pytest.skip(f"Không kết nối được MySQL ({exc}). Chạy `docker compose up -d db` để chạy test này.")
    conn.autocommit(False)
    conn.begin()
    try:
        yield conn
    finally:
        conn.rollback()
        conn.close()


@pytest.fixture
def db_client(db_conn: Connection) -> Iterator[TestClient]:
    app.dependency_overrides[get_conn] = lambda: db_conn
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.pop(get_conn, None)
