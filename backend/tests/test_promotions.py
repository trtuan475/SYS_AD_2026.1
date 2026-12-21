"""Test API khuyến mãi (A4): /admin/promotions và POST /promotions/validate.

Dùng `db_client` (tests/conftest.py): mọi dữ liệu tạo trong test được ROLLBACK sau khi chạy.
Cần seed Auth (customer1, staff1, admin1) và seed Catalog (sản phẩm có biến thể).
"""

from datetime import UTC, datetime, timedelta
from itertools import count

import pytest
from pymysql.connections import Connection

from tests.helpers import login_as

_unique = count(1)


def _iso(days: int) -> str:
    return (datetime.now(UTC) + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _code() -> str:
    return f"TP{next(_unique):05d}"


def _body(**overrides) -> dict:
    body = {
        "name": "Khuyến mãi thử",
        "code": _code(),
        "discountType": "PERCENTAGE",
        "discountValue": 10,
        "minOrderValue": 0,
        "productIds": [],
        "startDate": _iso(-1),
        "endDate": _iso(30),
    }
    body.update(overrides)
    return body


def _create(client, **overrides) -> dict:
    res = client.post("/api/v1/admin/promotions", json=_body(**overrides))
    assert res.status_code == 201, res.text
    return res.json()["promotion"]


def _error_code(res) -> str:
    return res.json()["error"]["code"]


def _me(client) -> int:
    return client.get("/api/v1/users/me").json()["user"]["userId"]


def _product_ids(conn: Connection, how_many: int) -> list[int]:
    with conn.cursor() as cur:
        cur.execute("SELECT product_id FROM product ORDER BY product_id LIMIT %s", (how_many,))
        return [row["product_id"] for row in cur.fetchall()]


def _variants_of_two_products(conn: Connection) -> list[dict]:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT MIN(v.variant_id) AS variant_id, v.product_id, MIN(v.price) AS price "
            "FROM product_variant v GROUP BY v.product_id ORDER BY v.product_id LIMIT 2"
        )
        return cur.fetchall()


def _set_cart(conn: Connection, user_id: int, lines: list[tuple[int, int, int]]) -> None:
    """Đặt giỏ của user: mỗi phần tử là (variant_id, số lượng, đơn giá)."""
    with conn.cursor() as cur:
        cur.execute("SELECT cart_id FROM shopping_cart WHERE user_id = %s", (user_id,))
        row = cur.fetchone()
        if row is None:
            cur.execute("INSERT INTO shopping_cart (user_id) VALUES (%s)", (user_id,))
            cart_id = cur.lastrowid
        else:
            cart_id = row["cart_id"]
        cur.execute("DELETE FROM cart_item WHERE cart_id = %s", (cart_id,))
        for variant_id, quantity, unit_price in lines:
            cur.execute(
                "INSERT INTO cart_item (cart_id, variant_id, quantity, unit_price) VALUES (%s, %s, %s, %s)",
                (cart_id, variant_id, quantity, unit_price),
            )


def _create_order(conn: Connection, user_id: int, promotion_id: int, order_status: str) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO orders (user_id, promotion_id, recipient_name, shipping_address, contact_phone, subtotal, "
            "total_amount, order_status) VALUES (%s, %s, 'Người nhận', '1 Đường Test', '0900000000', 100000, "
            "100000, %s)",
            (user_id, promotion_id, order_status),
        )


# ---- Phân quyền ----


def test_admin_endpoints_require_admin_role(db_client):
    assert db_client.get("/api/v1/admin/promotions").status_code == 401

    for role in ("CUSTOMER", "STAFF"):
        login_as(db_client, role)
        assert db_client.get("/api/v1/admin/promotions").status_code == 403, role
        assert db_client.post("/api/v1/admin/promotions", json=_body()).status_code == 403, role
        assert db_client.patch("/api/v1/admin/promotions/1/status", json={"isActive": False}).status_code == 403, role


# ---- Tạo, đọc, sửa ----


def test_create_promotion(db_client):
    login_as(db_client, "ADMIN")

    promotion = _create(db_client, name="  Sale cuối năm  ", discountValue=15, minOrderValue=200000)

    assert promotion["name"] == "Sale cuối năm"
    assert promotion["discountType"] == "PERCENTAGE"
    assert promotion["discountValue"] == 15
    assert promotion["minOrderValue"] == 200000
    assert promotion["productIds"] == []
    assert promotion["isActive"] is True
    assert promotion["state"] == "RUNNING"
    assert promotion["usedCount"] == 0
    assert promotion["startDate"].endswith("Z")
    fetched = db_client.get(f"/api/v1/admin/promotions/{promotion['promotionId']}")
    assert fetched.status_code == 200
    assert fetched.json()["promotion"] == promotion


def test_product_list_is_replaced_on_update(db_client, db_conn):
    first, second = _product_ids(db_conn, 2)
    login_as(db_client, "ADMIN")
    promotion = _create(db_client, productIds=[second, first, first])
    promotion_id = promotion["promotionId"]
    assert promotion["productIds"] == sorted([first, second])  # bỏ trùng

    only_first = db_client.put(
        f"/api/v1/admin/promotions/{promotion_id}", json=_body(code=promotion["code"], productIds=[first])
    )
    assert only_first.status_code == 200
    assert only_first.json()["promotion"]["productIds"] == [first]

    everything = db_client.put(
        f"/api/v1/admin/promotions/{promotion_id}", json=_body(code=promotion["code"], productIds=[])
    )
    assert everything.json()["promotion"]["productIds"] == []  # rỗng: áp dụng cho mọi sản phẩm


@pytest.mark.parametrize(
    "overrides",
    [
        {"code": "AB"},
        {"code": "sale10"},
        {"code": "A" * 21},
        {"code": "SALE 10"},
        {"name": "   "},
        {"discountType": "PERCENTAGE", "discountValue": 101},
        {"discountValue": 0},
        {"minOrderValue": -1},
        {"discountType": "OTHER"},
        {"startDate": _iso(10), "endDate": _iso(5)},
        {"productIds": [0]},
    ],
)
def test_create_rejects_invalid_input(db_client, overrides):
    login_as(db_client, "ADMIN")

    res = db_client.post("/api/v1/admin/promotions", json=_body(**overrides))

    assert res.status_code == 400, overrides


def test_create_rejects_unknown_product(db_client):
    login_as(db_client, "ADMIN")

    res = db_client.post("/api/v1/admin/promotions", json=_body(productIds=[999999999]))

    assert res.status_code == 400
    assert res.json()["error"]["details"] == {"productIds": [999999999]}


def test_create_duplicate_code_is_rejected(db_client):
    login_as(db_client, "ADMIN")
    promotion = _create(db_client)

    res = db_client.post("/api/v1/admin/promotions", json=_body(code=promotion["code"]))

    assert res.status_code == 409
    assert _error_code(res) == "PROMO_CODE_TAKEN"


def test_update_cannot_take_another_promotions_code(db_client):
    login_as(db_client, "ADMIN")
    first = _create(db_client)
    second = _create(db_client)
    url = f"/api/v1/admin/promotions/{second['promotionId']}"

    clash = db_client.put(url, json=_body(code=first["code"]))
    same = db_client.put(url, json=_body(code=second["code"], name="Đổi tên"))

    assert clash.status_code == 409
    assert _error_code(clash) == "PROMO_CODE_TAKEN"
    assert same.status_code == 200
    assert same.json()["promotion"]["name"] == "Đổi tên"


def test_unknown_promotion_is_not_found(db_client):
    login_as(db_client, "ADMIN")
    url = "/api/v1/admin/promotions/999999999"

    assert db_client.get(url).status_code == 404
    assert db_client.put(url, json=_body()).status_code == 404
    assert db_client.patch(f"{url}/status", json={"isActive": False}).status_code == 404


def test_set_status_switches_state(db_client):
    login_as(db_client, "ADMIN")
    promotion_id = _create(db_client)["promotionId"]
    url = f"/api/v1/admin/promotions/{promotion_id}/status"

    off = db_client.patch(url, json={"isActive": False}).json()["promotion"]
    on = db_client.patch(url, json={"isActive": True}).json()["promotion"]

    assert (off["isActive"], off["state"]) == (False, "INACTIVE")
    assert (on["isActive"], on["state"]) == (True, "RUNNING")


# ---- Danh sách: lọc, tìm, phân trang ----


def test_list_filters_by_state_and_search(db_client):
    login_as(db_client, "ADMIN")
    token = f"zq{next(_unique)}x"
    _create(db_client, name=f"{token} đang chạy")
    _create(db_client, name=f"{token} sắp tới", startDate=_iso(5), endDate=_iso(10))
    _create(db_client, name=f"{token} hết hạn", startDate=_iso(-10), endDate=_iso(-5))
    _create(db_client, name=f"{token} đã tắt", isActive=False)

    def names(**params) -> list[str]:
        res = db_client.get("/api/v1/admin/promotions", params={"q": token, **params})
        assert res.status_code == 200
        return [item["name"] for item in res.json()["items"]]

    assert len(names()) == 4
    assert names(state="RUNNING") == [f"{token} đang chạy"]
    assert names(state="SCHEDULED") == [f"{token} sắp tới"]
    assert names(state="EXPIRED") == [f"{token} hết hạn"]
    assert names(state="INACTIVE") == [f"{token} đã tắt"]
    assert db_client.get("/api/v1/admin/promotions", params={"state": "BOGUS"}).status_code == 400


def test_list_search_by_code_and_pagination(db_client):
    login_as(db_client, "ADMIN")
    token = f"zp{next(_unique)}y"
    created = [_create(db_client, name=f"{token} {n}") for n in range(3)]

    page1 = db_client.get("/api/v1/admin/promotions", params={"q": token, "limit": 2}).json()
    page2 = db_client.get("/api/v1/admin/promotions", params={"q": token, "limit": 2, "page": 2}).json()
    by_code = db_client.get("/api/v1/admin/promotions", params={"q": created[0]["code"]}).json()

    assert page1["meta"] == {"page": 1, "limit": 2, "total": 3}
    assert len(page1["items"]) == 2
    assert len(page2["items"]) == 1
    ids = [item["promotionId"] for item in page1["items"] + page2["items"]]
    assert ids == sorted(ids, reverse=True)  # mới tạo trước
    assert [item["promotionId"] for item in by_code["items"]] == [created[0]["promotionId"]]


def test_list_search_treats_percent_as_plain_text(db_client):
    login_as(db_client, "ADMIN")
    token = f"zr{next(_unique)}z"
    _create(db_client, name=f"{token} 100% off")
    _create(db_client, name=f"{token} 100 off")

    res = db_client.get("/api/v1/admin/promotions", params={"q": f"{token} 100%"}).json()

    assert [item["name"] for item in res["items"]] == [f"{token} 100% off"]


def test_used_count_ignores_cancelled_orders(db_client, db_conn):
    login_as(db_client, "ADMIN")
    promotion_id = _create(db_client)["promotionId"]
    with db_conn.cursor() as cur:
        cur.execute("SELECT user_id FROM user WHERE username = 'customer1'")
        user_id = cur.fetchone()["user_id"]
    _create_order(db_conn, user_id, promotion_id, "PENDING")
    _create_order(db_conn, user_id, promotion_id, "CANCELLED")

    promotion = db_client.get(f"/api/v1/admin/promotions/{promotion_id}").json()["promotion"]

    assert promotion["usedCount"] == 1


# ---- POST /promotions/validate ----


def test_validate_requires_customer_role(db_client):
    body = {"code": "SALE15"}

    assert db_client.post("/api/v1/promotions/validate", json=body).status_code == 401
    for role in ("STAFF", "ADMIN"):
        login_as(db_client, role)
        assert db_client.post("/api/v1/promotions/validate", json=body).status_code == 403, role


def test_validate_with_empty_cart(db_client, db_conn):
    login_as(db_client, "CUSTOMER")
    _set_cart(db_conn, _me(db_client), [])

    res = db_client.post("/api/v1/promotions/validate", json={"code": "SALE15"})

    assert res.status_code == 400
    assert _error_code(res) == "CART_EMPTY"


def test_validate_returns_discount_for_current_cart(db_client, db_conn):
    first, second = _variants_of_two_products(db_conn)
    login_as(db_client, "ADMIN")
    promotion = _create(db_client, discountValue=10)
    login_as(db_client, "CUSTOMER")
    price_1, price_2 = int(first["price"]), int(second["price"])
    _set_cart(db_conn, _me(db_client), [(first["variant_id"], 2, price_1), (second["variant_id"], 1, price_2)])
    subtotal = price_1 * 2 + price_2

    res = db_client.post("/api/v1/promotions/validate", json={"code": promotion["code"].lower()})

    assert res.status_code == 200, res.text
    assert res.json() == {
        "promotionId": promotion["promotionId"],
        "code": promotion["code"],
        "discountType": "PERCENTAGE",
        "discountAmount": subtotal * 10 // 100,
        "eligibleSubtotal": subtotal,
        "subtotal": subtotal,
        "totalBeforeShipping": subtotal - subtotal * 10 // 100,
    }


def test_validate_errors_follow_contract(db_client, db_conn):
    first, second = _variants_of_two_products(db_conn)
    login_as(db_client, "ADMIN")
    expired = _create(db_client, startDate=_iso(-10), endDate=_iso(-5))
    other_product_only = _create(db_client, productIds=[second["product_id"]])
    login_as(db_client, "CUSTOMER")
    _set_cart(db_conn, _me(db_client), [(first["variant_id"], 1, int(first["price"]))])

    def error_of(code: str) -> str:
        res = db_client.post("/api/v1/promotions/validate", json={"code": code})
        assert res.status_code == 400, code
        return _error_code(res)

    assert error_of("NOPE9999") == "PROMO_NOT_FOUND"
    assert error_of(expired["code"]) == "PROMO_EXPIRED"
    assert error_of(other_product_only["code"]) == "PROMO_NOT_APPLICABLE"
