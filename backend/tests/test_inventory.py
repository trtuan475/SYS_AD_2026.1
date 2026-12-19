"""Test A2 (Manage Inventory) & contract reserve_stock / release_stock / commit_stock."""

import pytest

from app.errors import AppError
from app.services import inventory_service
from tests.helpers import login_as

INVENTORY = "/api/v1/inventory"


def test_inventory_list_and_low_stock_filter(db_client):
    login_as(db_client, "CUSTOMER")
    assert db_client.get(INVENTORY).status_code == 403

    login_as(db_client, "STAFF")
    res = db_client.get(INVENTORY, params={"lowStockOnly": "true", "threshold": 5})
    assert res.status_code == 200
    items = res.json()["data"]
    assert len(items) > 0
    assert all(i["availableQuantity"] <= 5 for i in items)


def test_update_stock_and_block_below_reserved(db_client, db_conn):
    """TC-A2-01, TC-A2-02, TC-A2-03."""
    inventory_service.reserve_stock(db_conn, [{"variant_id": 1, "quantity": 5}])

    login_as(db_client, "STAFF")
    ok = db_client.patch(f"{INVENTORY}/1", json={"quantity": 50})
    assert ok.status_code == 200
    assert ok.json()["quantity"] == 50
    assert ok.json()["reservedQuantity"] == 5
    assert ok.json()["availableQuantity"] == 45

    neg = db_client.patch(f"{INVENTORY}/1", json={"quantity": -5})
    assert neg.status_code == 400

    below = db_client.patch(f"{INVENTORY}/1", json={"quantity": 3})
    assert below.status_code == 409
    assert below.json()["error"]["code"] == "STOCK_BELOW_RESERVED"


def test_reserve_release_commit_stock_contract(db_conn):
    """Kiểm thử 3 hàm giao tiếp với module Order (Cách B)."""
    before = inventory_service.get_stock(db_conn, 2)
    qty0 = before["quantity"]

    # 1. Reserve
    inventory_service.reserve_stock(db_conn, [{"variantId": 2, "quantity": 4}])
    after_res = inventory_service.get_stock(db_conn, 2)
    assert after_res["quantity"] == qty0
    assert after_res["reserved_quantity"] == 4
    assert after_res["available_quantity"] == qty0 - 4

    # 2. Release một phần
    inventory_service.release_stock(db_conn, [{"variant_id": 2, "quantity": 1}])
    after_rel = inventory_service.get_stock(db_conn, 2)
    assert after_rel["reserved_quantity"] == 3

    # 3. Commit phần còn lại
    inventory_service.commit_stock(db_conn, [{"variant_id": 2, "quantity": 3}])
    after_com = inventory_service.get_stock(db_conn, 2)
    assert after_com["quantity"] == qty0 - 3
    assert after_com["reserved_quantity"] == 0


def test_reserve_stock_out_of_stock_raises_409(db_conn):
    """TC-A2-04: đặt vượt quá tồn kho khả dụng → 409 OUT_OF_STOCK."""
    with pytest.raises(AppError) as exc:
        inventory_service.reserve_stock(db_conn, [{"variant_id": 60, "quantity": 1}])
    assert (exc.value.status, exc.value.code) == (409, "OUT_OF_STOCK")
