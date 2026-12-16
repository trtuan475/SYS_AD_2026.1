"""Test cần MySQL: dữ liệu seed, transaction, rollback sau test."""

import pytest

from app.db import transaction


def count_users(conn, username: str) -> int:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS n FROM user WHERE username = %s", (username,))
        return cur.fetchone()["n"]


def insert_user(conn, username: str) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO user (username, email, password_hash) VALUES (%s, %s, 'x')",
            (username, f"{username}@test.vn"),
        )


def test_seed_accounts_exist(db_conn):
    with db_conn.cursor() as cur:
        cur.execute(
            "SELECT username, role, status FROM user WHERE username IN "
            "('customer1', 'staff1', 'admin1', 'customer2') ORDER BY username"
        )
        rows = {r["username"]: (r["role"], r["status"]) for r in cur.fetchall()}
    assert rows == {
        "admin1": ("ADMIN", "ACTIVE"),
        "customer1": ("CUSTOMER", "ACTIVE"),
        "customer2": ("CUSTOMER", "INACTIVE"),
        "staff1": ("STAFF", "ACTIVE"),
    }


def test_transaction_rolls_back_on_error(db_conn):
    with pytest.raises(RuntimeError):
        with transaction(db_conn):
            insert_user(db_conn, "tx_fail")
            raise RuntimeError("boom")
    assert count_users(db_conn, "tx_fail") == 0


def test_transaction_keeps_work_on_success(db_conn):
    with transaction(db_conn):
        insert_user(db_conn, "tx_ok")
    assert count_users(db_conn, "tx_ok") == 1


def test_db_client_health(db_client):
    res = db_client.get("/api/v1/health/db")
    assert res.status_code == 200
    assert res.json()["db"] == "up"
