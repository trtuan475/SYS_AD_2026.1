from contextlib import nullcontext
from unittest.mock import MagicMock

import pytest

from app.dependencies.auth import CurrentUser
from app.errors import AppError
from app.models import checkout_model
from app.routers import orders
from app.schemas.checkout import OrderStatusUpdate

STAFF = CurrentUser(user_id=2, role="STAFF", username="staff1")
ADMIN = CurrentUser(user_id=1, role="ADMIN", username="admin1")


def test_a3_02_confirmed_to_shipping(monkeypatch):
    conn = MagicMock()

    monkeypatch.setattr(orders, "transaction", lambda _conn: nullcontext())
    monkeypatch.setattr(
        orders.model,
        "get_order",
        MagicMock(return_value={"order_id": 101, "order_status": "CONFIRMED"}),
    )

    mark_mock = MagicMock()
    shipping_mock = MagicMock()

    monkeypatch.setattr(orders.model, "mark_order_status", mark_mock)
    monkeypatch.setattr(orders.model, "update_shipping", shipping_mock)

    result = orders.admin_update_status(
        101,
        OrderStatusUpdate(
            status="SHIPPING",
            carrier="GHN",
            tracking_number="GHN123456",
        ),
        STAFF,
        conn,
    )

    mark_mock.assert_called_once_with(conn, 101, "SHIPPING")
    shipping_mock.assert_called_once_with(conn, 101, "GHN", "GHN123456", "SHIPPED")
    assert result["order_status"] == "CONFIRMED"  # Mock trả lại dữ liệu ban đầu.


def test_a3_03_shipping_to_delivered(monkeypatch):
    conn = MagicMock()

    monkeypatch.setattr(orders, "transaction", lambda _conn: nullcontext())
    monkeypatch.setattr(
        orders.model,
        "get_order",
        MagicMock(return_value={"order_id": 101, "order_status": "SHIPPING"}),
    )

    mark_mock = MagicMock()
    shipping_mock = MagicMock()

    monkeypatch.setattr(orders.model, "mark_order_status", mark_mock)
    monkeypatch.setattr(orders.model, "update_shipping", shipping_mock)

    orders.admin_update_status(
        101,
        OrderStatusUpdate(
            status="DELIVERED",
            carrier="GHN",
            tracking_number="GHN123456",
        ),
        STAFF,
        conn,
    )

    mark_mock.assert_called_once_with(conn, 101, "DELIVERED")
    shipping_mock.assert_called_once_with(conn, 101, "GHN", "GHN123456", "DELIVERED")


def test_a3_04_pending_cannot_move_to_shipping(monkeypatch):
    conn = MagicMock()

    monkeypatch.setattr(orders, "transaction", lambda _conn: nullcontext())
    monkeypatch.setattr(
        orders.model,
        "get_order",
        MagicMock(return_value={"order_id": 101, "order_status": "PENDING"}),
    )

    mark_mock = MagicMock()
    shipping_mock = MagicMock()

    monkeypatch.setattr(orders.model, "mark_order_status", mark_mock)
    monkeypatch.setattr(orders.model, "update_shipping", shipping_mock)

    with pytest.raises(AppError) as exc:
        orders.admin_update_status(
            101,
            OrderStatusUpdate(status="SHIPPING"),
            STAFF,
            conn,
        )

    assert exc.value.status == 409
    assert exc.value.code == "INVALID_ORDER_TRANSITION"
    mark_mock.assert_not_called()
    shipping_mock.assert_not_called()


def test_a3_delivered_order_cannot_move_back_to_shipping(monkeypatch):
    conn = MagicMock()

    monkeypatch.setattr(orders, "transaction", lambda _conn: nullcontext())
    monkeypatch.setattr(
        orders.model,
        "get_order",
        MagicMock(return_value={"order_id": 101, "order_status": "DELIVERED"}),
    )

    with pytest.raises(AppError) as exc:
        orders.admin_update_status(
            101,
            OrderStatusUpdate(status="SHIPPING"),
            STAFF,
            conn,
        )

    assert exc.value.status == 409
    assert exc.value.code == "INVALID_ORDER_TRANSITION"


def test_a3_05_customer_cannot_access_staff_order_endpoint(db_client):
    from tests.helpers import login_as

    login_as(db_client, "CUSTOMER")

    response = db_client.patch(
        "/api/v1/admin/orders/1/status",
        json={"status": "SHIPPING"},
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_staff_cannot_cancel_pending_order(monkeypatch):
    conn = MagicMock()
    monkeypatch.setattr(orders, "transaction", lambda _conn: nullcontext())
    monkeypatch.setattr(
        orders.model,
        "get_order",
        MagicMock(return_value={"order_id": 101, "order_status": "PENDING"}),
    )
    cancel_mock = MagicMock()
    monkeypatch.setattr(orders.order_service, "cancel_pending", cancel_mock)

    with pytest.raises(AppError) as exc:
        orders.admin_update_status(
            101,
            OrderStatusUpdate(status="CANCELLED"),
            STAFF,
            conn,
        )

    assert exc.value.status == 409
    assert exc.value.code == "INVALID_ORDER_TRANSITION"
    cancel_mock.assert_not_called()


def test_shipping_requires_carrier_and_tracking_number(monkeypatch):
    conn = MagicMock()
    monkeypatch.setattr(orders, "transaction", lambda _conn: nullcontext())
    monkeypatch.setattr(
        orders.model,
        "get_order",
        MagicMock(return_value={"order_id": 101, "order_status": "CONFIRMED"}),
    )
    shipping_mock = MagicMock()
    mark_mock = MagicMock()
    monkeypatch.setattr(orders.model, "update_shipping", shipping_mock)
    monkeypatch.setattr(orders.model, "mark_order_status", mark_mock)

    with pytest.raises(AppError) as exc:
        orders.admin_update_status(
            101,
            OrderStatusUpdate(status="SHIPPING"),
            STAFF,
            conn,
        )

    assert exc.value.status == 400
    assert exc.value.code == "SHIPPING_INFO_REQUIRED"
    shipping_mock.assert_not_called()
    mark_mock.assert_not_called()


def test_admin_can_cancel_pending_order(monkeypatch):
    conn = MagicMock()
    monkeypatch.setattr(orders, "transaction", lambda _conn: nullcontext())
    monkeypatch.setattr(
        orders.model,
        "get_order",
        MagicMock(return_value={"order_id": 101, "order_status": "PENDING"}),
    )
    cancel_mock = MagicMock()
    monkeypatch.setattr(orders.order_service, "cancel_pending", cancel_mock)

    orders.admin_update_status(
        101,
        OrderStatusUpdate(status="CANCELLED"),
        ADMIN,
        conn,
    )

    cancel_mock.assert_called_once_with(conn, 101, "ADMIN_CANCELLED")


def test_update_shipping_preserves_carrier_and_tracking_when_delivered():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value

    checkout_model.update_shipping(conn, 101, None, None, "DELIVERED")

    sql, params = cursor.execute.call_args.args
    normalized_sql = " ".join(sql.split())
    assert "carrier=COALESCE(VALUES(carrier),carrier)" in normalized_sql
    assert "tracking_number=COALESCE(VALUES(tracking_number),tracking_number)" in normalized_sql
    assert params == (101, None, None, "DELIVERED", "DELIVERED", "DELIVERED")
