from unittest.mock import MagicMock

import pytest

from app.errors import AppError
from app.services import cart_service, order_service

# =========================================================
# U6 - MANAGE SHOPPING CART
# =========================================================


def test_u6_01_add_item_success(monkeypatch):
    conn = MagicMock()
    expected_cart = {
        "cart_id": 1,
        "items": [{"product_id": 11, "variant_id": 1, "quantity": 2, "unit_price": 100000}],
        "subtotal": 200000,
    }

    add_mock = MagicMock(return_value=11)
    detail_mock = MagicMock(return_value=expected_cart)
    record_mock = MagicMock()
    monkeypatch.setattr(cart_service.activity_service, "record_activity", record_mock)

    monkeypatch.setattr(cart_service.model, "add_cart_item", add_mock)
    monkeypatch.setattr(cart_service.model, "cart_detail", detail_mock)

    result = cart_service.add_item(conn, 10, 1, 2)

    add_mock.assert_called_once_with(conn, 10, 1, 2)
    record_mock.assert_called_once_with(conn, 10, None, 11, "ADD_TO_CART")
    detail_mock.assert_called_once_with(conn, 10)
    assert result == expected_cart
    assert result["subtotal"] == 200000


def test_add_item_succeeds_when_activity_recording_fails(monkeypatch, caplog):
    conn = MagicMock()
    cart = {"cart_id": 1, "items": [], "subtotal": 200000}
    monkeypatch.setattr(cart_service.model, "add_cart_item", MagicMock(return_value=11))
    monkeypatch.setattr(cart_service.model, "cart_detail", MagicMock(return_value=cart))
    monkeypatch.setattr(
        cart_service.activity_service, "record_activity", MagicMock(side_effect=RuntimeError("activity unavailable"))
    )

    assert cart_service.add_item(conn, 10, 1, 2) == cart
    assert "ADD_TO_CART" in caplog.text


def test_u6_02_add_item_exceeds_stock(monkeypatch):
    conn = MagicMock()

    cart_detail_mock = MagicMock()
    record_mock = MagicMock()
    monkeypatch.setattr(cart_service.activity_service, "record_activity", record_mock)
    monkeypatch.setattr(cart_service.model, "cart_detail", cart_detail_mock)

    monkeypatch.setattr(
        cart_service.model,
        "add_cart_item",
        MagicMock(side_effect=ValueError("OUT_OF_STOCK")),
    )

    with pytest.raises(AppError) as exc:
        cart_service.add_item(conn, 10, 1, 5)

    assert exc.value.status == 409
    assert exc.value.code == "OUT_OF_STOCK"
    cart_detail_mock.assert_not_called()
    record_mock.assert_not_called()


def test_u6_03_update_quantity_success(monkeypatch):
    conn = MagicMock()
    expected_cart = {
        "cart_id": 1,
        "items": [{"cart_item_id": 5, "quantity": 3}],
        "subtotal": 300000,
    }

    update_mock = MagicMock()
    detail_mock = MagicMock(return_value=expected_cart)

    monkeypatch.setattr(cart_service.model, "update_cart_item", update_mock)
    monkeypatch.setattr(cart_service.model, "cart_detail", detail_mock)

    result = cart_service.update_item(conn, 10, 5, 3)

    update_mock.assert_called_once_with(conn, 10, 5, 3)
    detail_mock.assert_called_once_with(conn, 10)
    assert result["items"][0]["quantity"] == 3


def test_u6_04_update_cart_item_not_owned_or_not_found(monkeypatch):
    conn = MagicMock()

    monkeypatch.setattr(
        cart_service.model,
        "update_cart_item",
        MagicMock(side_effect=LookupError("CART_ITEM_NOT_FOUND")),
    )

    with pytest.raises(AppError) as exc:
        cart_service.update_item(conn, 10, 999, 2)

    assert exc.value.status == 404
    assert exc.value.code == "NOT_FOUND"


def test_u6_update_quantity_exceeds_stock(monkeypatch):
    conn = MagicMock()

    monkeypatch.setattr(
        cart_service.model,
        "update_cart_item",
        MagicMock(side_effect=ValueError("OUT_OF_STOCK")),
    )

    with pytest.raises(AppError) as exc:
        cart_service.update_item(conn, 10, 5, 99)

    assert exc.value.status == 409
    assert exc.value.code == "OUT_OF_STOCK"


# =========================================================
# U7 - PLACE ORDER
# =========================================================


def valid_order_data():
    return {
        "recipient_name": "Test Customer",
        "shipping_address": "123 Test Street, Hanoi",
        "contact_phone": "0901234567",
        "delivery_note": None,
        "promotion_code": None,
        "payment_method": "VNPAY",
    }


def test_u7_01_create_order_success(monkeypatch):
    conn = MagicMock()
    rows = [
        {"product_id": 11, "variant_id": 1, "quantity": 2, "unit_price": 100000},
        {"product_id": 12, "variant_id": 2, "quantity": 1, "unit_price": 200000},
    ]

    monkeypatch.setattr(
        order_service.cart_service,
        "get_cart_items",
        MagicMock(return_value=rows),
    )
    reserve_mock = MagicMock()
    monkeypatch.setattr(order_service.inventory_service, "reserve_stock", reserve_mock)

    create_order_mock = MagicMock(return_value=101)
    create_payment_mock = MagicMock(return_value=201)
    clear_cart_mock = MagicMock()

    monkeypatch.setattr(order_service.model, "create_order_rows", create_order_mock)
    monkeypatch.setattr(order_service.model, "create_payment", create_payment_mock)
    monkeypatch.setattr(order_service.model, "clear_cart", clear_cart_mock)
    monkeypatch.setattr(order_service.secrets, "token_hex", lambda _n: "ABC123")

    order_id, payment_id, ref, total = order_service.create_order(conn, 10, valid_order_data())

    assert order_id == 101
    assert payment_id == 201
    assert ref.startswith("SHOP101")
    assert total == 430000

    reserve_mock.assert_called_once_with(
        conn,
        [
            {"variant_id": 1, "quantity": 2},
            {"variant_id": 2, "quantity": 1},
        ],
    )
    create_order_mock.assert_called_once()
    create_payment_mock.assert_called_once()
    clear_cart_mock.assert_not_called()


def test_u7_empty_cart_rejected(monkeypatch):
    conn = MagicMock()

    monkeypatch.setattr(
        order_service.cart_service,
        "get_cart_items",
        MagicMock(return_value=[]),
    )

    reserve_mock = MagicMock()
    monkeypatch.setattr(
        order_service.inventory_service,
        "reserve_stock",
        reserve_mock,
    )

    with pytest.raises(AppError) as exc:
        order_service.create_order(conn, 10, valid_order_data())

    assert exc.value.status == 400
    assert exc.value.code == "EMPTY_CART"
    reserve_mock.assert_not_called()


def test_u7_02_insufficient_stock_does_not_create_order(monkeypatch):
    conn = MagicMock()
    rows = [{"product_id": 11, "variant_id": 1, "quantity": 4, "unit_price": 100000}]

    monkeypatch.setattr(
        order_service.cart_service,
        "get_cart_items",
        MagicMock(return_value=rows),
    )
    monkeypatch.setattr(
        order_service.inventory_service,
        "reserve_stock",
        MagicMock(side_effect=AppError(409, "OUT_OF_STOCK", "Insufficient stock")),
    )

    create_order_mock = MagicMock()
    create_payment_mock = MagicMock()
    clear_cart_mock = MagicMock()

    monkeypatch.setattr(order_service.model, "create_order_rows", create_order_mock)
    monkeypatch.setattr(order_service.model, "create_payment", create_payment_mock)
    monkeypatch.setattr(order_service.model, "clear_cart", clear_cart_mock)

    with pytest.raises(AppError) as exc:
        order_service.create_order(conn, 10, valid_order_data())

    assert exc.value.code == "OUT_OF_STOCK"
    create_order_mock.assert_not_called()
    create_payment_mock.assert_not_called()
    clear_cart_mock.assert_not_called()


# =========================================================
# U7 - CANCEL PENDING ORDER
# =========================================================


class FakeCursor:
    def __init__(self, fetchone_values=None):
        self.fetchone_values = list(fetchone_values or [])
        self.executed = []

    def execute(self, sql, params=None):
        self.executed.append((sql, params))

    def fetchone(self):
        if self.fetchone_values:
            return self.fetchone_values.pop(0)
        return None

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


class FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor


def test_cancel_pending_order_releases_reserved_stock(monkeypatch):
    cursor = FakeCursor([{"order_status": "PENDING"}])
    conn = FakeConnection(cursor)

    items = [{"variant_id": 1, "quantity": 2}]
    monkeypatch.setattr(order_service.model, "order_items_stock", MagicMock(return_value=items))
    release_mock = MagicMock()
    monkeypatch.setattr(order_service.inventory_service, "release_stock", release_mock)

    mark_mock = MagicMock()
    monkeypatch.setattr(order_service.model, "mark_order_status", mark_mock)

    order_service.cancel_pending(conn, 101, "CUSTOMER_CANCELLED")

    release_mock.assert_called_once_with(conn, items)
    mark_mock.assert_called_once_with(conn, 101, "CANCELLED")
    assert any("UPDATE payment" in sql for sql, _ in cursor.executed)


def test_cannot_cancel_confirmed_order(monkeypatch):
    cursor = FakeCursor([{"order_status": "CONFIRMED"}])
    conn = FakeConnection(cursor)

    release_mock = MagicMock()
    monkeypatch.setattr(order_service.inventory_service, "release_stock", release_mock)

    with pytest.raises(AppError) as exc:
        order_service.cancel_pending(conn, 101)

    assert exc.value.status == 409
    assert exc.value.code == "ORDER_NOT_CANCELLABLE"
    release_mock.assert_not_called()


# =========================================================
# U7 - PAYMENT CALLBACK PROCESSING
# =========================================================


def test_u7_05_duplicate_success_callback_is_idempotent(monkeypatch):
    cursor = FakeCursor([{"payment_status": "SUCCESS"}])
    conn = FakeConnection(cursor)

    commit_mock = MagicMock()
    monkeypatch.setattr(order_service.inventory_service, "commit_stock", commit_mock)

    payment = {
        "payment_id": 201,
        "order_id": 101,
        "order_status": "PENDING",
    }

    result = order_service.process_payment_success(conn, payment, "PROVIDER-001", "00", "Payment success")

    assert result == "DUPLICATE"
    commit_mock.assert_not_called()


def test_u7_06_late_success_callback_does_not_revive_order(monkeypatch):
    cursor = FakeCursor([{"payment_status": "PENDING"}])
    conn = FakeConnection(cursor)

    payment = {
        "payment_id": 201,
        "order_id": 101,
        "order_status": "CANCELLED",
        "expires_at": None,
        "user_id": 10,
    }

    update_mock = MagicMock()
    monkeypatch.setattr(order_service.model, "update_payment_result", update_mock)

    commit_mock = MagicMock()
    monkeypatch.setattr(order_service.inventory_service, "commit_stock", commit_mock)

    result = order_service.process_payment_success(conn, payment, "PROVIDER-LATE", "00", "Late payment")

    assert result == "LATE"
    update_mock.assert_called_once()
    assert update_mock.call_args.args[2] == "SUCCESS"
    commit_mock.assert_not_called()


def test_u7_success_callback_commits_stock_and_confirms_order(monkeypatch):
    cursor = FakeCursor([{"payment_status": "PENDING"}])
    conn = FakeConnection(cursor)

    payment = {
        "payment_id": 201,
        "order_id": 101,
        "order_status": "PENDING",
        "expires_at": None,
        "user_id": 10,
    }
    items = [{"variant_id": 1, "quantity": 2}]

    monkeypatch.setattr(order_service.model, "order_items_stock", MagicMock(return_value=items))
    commit_mock = MagicMock()
    monkeypatch.setattr(order_service.inventory_service, "commit_stock", commit_mock)

    update_mock = MagicMock()
    mark_mock = MagicMock()
    monkeypatch.setattr(order_service.model, "update_payment_result", update_mock)
    monkeypatch.setattr(order_service.model, "mark_order_status", mark_mock)
    clear_purchased_mock = MagicMock()
    activity_mock = MagicMock()
    monkeypatch.setattr(order_service.model, "clear_purchased_items", clear_purchased_mock)
    monkeypatch.setattr(order_service.model, "record_purchase_activity", activity_mock)

    result = order_service.process_payment_success(conn, payment, "PROVIDER-001", "00", "Payment success")

    assert result == "SUCCESS"
    commit_mock.assert_called_once_with(conn, items)
    update_mock.assert_called_once()
    assert update_mock.call_args.args[2] == "SUCCESS"
    mark_mock.assert_called_once_with(conn, 101, "CONFIRMED")
    clear_purchased_mock.assert_called_once_with(conn, 10, items)
    activity_mock.assert_called_once_with(conn, 10, 101)
    assert any("INSERT INTO shipment" in sql for sql, _ in cursor.executed)


def test_u7_promotion_uses_c3_contract_and_preserves_promo_error(monkeypatch):
    conn = MagicMock()
    rows = [{"product_id": 7, "variant_id": 3, "quantity": 2, "unit_price": 200000}]
    monkeypatch.setattr(order_service.cart_service, "get_cart_items", MagicMock(return_value=rows))
    validate = MagicMock(return_value={"promotion_id": 15, "discount_amount": 60000})
    monkeypatch.setattr(order_service.promotion_service, "validate_promotion", validate)
    monkeypatch.setattr(order_service.inventory_service, "reserve_stock", MagicMock())
    monkeypatch.setattr(order_service.model, "create_order_rows", MagicMock(return_value=701))
    monkeypatch.setattr(order_service.model, "create_payment", MagicMock(return_value=801))
    monkeypatch.setattr(order_service.model, "clear_cart", MagicMock())

    _, _, _, total = order_service.create_order(conn, 10, {**valid_order_data(), "promotion_code": "SALE15"})

    validate.assert_called_once_with(
        conn,
        "SALE15",
        [{"product_id": 7, "variant_id": 3, "quantity": 2, "unit_price": 200000}],
        400000,
    )
    # 400k - 60k + 30k shipping
    assert total == 370000


def test_u7_promotion_error_is_not_rewritten(monkeypatch):
    conn = MagicMock()
    rows = [{"product_id": 7, "variant_id": 3, "quantity": 1, "unit_price": 400000}]
    monkeypatch.setattr(order_service.cart_service, "get_cart_items", MagicMock(return_value=rows))
    promo_error = AppError(400, "PROMO_EXPIRED", "Mã đã hết hạn")
    monkeypatch.setattr(order_service.promotion_service, "validate_promotion", MagicMock(side_effect=promo_error))

    with pytest.raises(AppError) as exc:
        order_service.create_order(conn, 10, {**valid_order_data(), "promotion_code": "OLD10"})
    assert exc.value.code == "PROMO_EXPIRED"


def test_u7_free_shipping_from_500k_after_discount(monkeypatch):
    conn = MagicMock()
    rows = [{"product_id": 7, "variant_id": 3, "quantity": 1, "unit_price": 550000}]
    monkeypatch.setattr(order_service.cart_service, "get_cart_items", MagicMock(return_value=rows))
    monkeypatch.setattr(order_service.inventory_service, "reserve_stock", MagicMock())
    create_order = MagicMock(return_value=702)
    monkeypatch.setattr(order_service.model, "create_order_rows", create_order)
    monkeypatch.setattr(order_service.model, "create_payment", MagicMock(return_value=802))
    monkeypatch.setattr(order_service.model, "clear_cart", MagicMock())

    _, _, _, total = order_service.create_order(conn, 10, valid_order_data())

    assert total == 550000
    assert create_order.call_args.args[6] == 0  # shipping fee


def test_c3_get_cart_items_returns_promotion_contract(monkeypatch):
    conn = MagicMock()
    rows = [
        {"product_id": 8, "variant_id": 3, "quantity": 2, "unit_price": 150000},
        {"product_id": 9, "variant_id": 4, "quantity": 1, "unit_price": 200000},
    ]
    monkeypatch.setattr(cart_service.model, "get_cart_rows_for_checkout", MagicMock(return_value=rows))

    result = cart_service.get_cart_items(conn, 10)

    assert result == rows
    assert all(set(item) == {"product_id", "variant_id", "quantity", "unit_price"} for item in result)
