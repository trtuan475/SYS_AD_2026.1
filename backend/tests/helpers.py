"""Helper dùng chung cho test API. Dùng với fixture `db_client` (tests/conftest.py).

def test_get_cart(db_client):
    login_as(db_client, "CUSTOMER")
    res = db_client.get("/api/v1/cart")
"""

import os

from fastapi.testclient import TestClient

SEED_PASSWORD = os.getenv("SEED_ACCOUNT_PASSWORD", "Demo1234")

# Tài khoản seed (backend/db/seeds/001_auth_seed.sql)
SEED_USERS = {"CUSTOMER": "customer1", "STAFF": "staff1", "ADMIN": "admin1"}


def login_as(client: TestClient, role: str) -> dict:
    """Đăng nhập bằng tài khoản seed của role; cookie `sid` được giữ trong client. Trả user."""
    res = client.post(
        "/api/v1/auth/login",
        json={"identifier": SEED_USERS[role], "password": SEED_PASSWORD},
    )
    assert res.status_code == 200, res.text
    return res.json()["user"]
