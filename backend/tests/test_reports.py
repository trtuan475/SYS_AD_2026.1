"""Test API báo cáo bán hàng (A5): GET /admin/reports/sales.

Dùng `db_client` (tests/conftest.py): mọi dữ liệu tạo trong test được ROLLBACK sau khi chạy.
Đơn mẫu đặt vào năm 2031 để không lẫn với đơn trong seed. Cần seed Auth và seed Catalog.
"""

import pytest
from pymysql.connections import Connection

from app.services import report_service
from tests.helpers import login_as

URL = "/api/v1/admin/reports/sales"


def _get(client, **overrides):
    params = {"type": "REVENUE_SUMMARY", "startDate": "2031-03-08", "endDate": "2031-03-12"}
    params.update(overrides)
    return client.get(URL, params=params)


def _products(conn: Connection) -> list[dict]:
    """Mỗi sản phẩm trong seed một dòng: product_id, category_id, variant_id (biến thể đầu tiên)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.product_id, p.category_id, MIN(v.variant_id) AS variant_id FROM product p "
            "JOIN product_variant v ON v.product_id = p.product_id GROUP BY p.product_id, p.category_id "
            "ORDER BY p.product_id"
        )
        return cur.fetchall()


def _create_order(
    conn: Connection,
    order_status: str,
    total: int,
    created_at: str,
    discount: int = 0,
    items: tuple[tuple[int, int, int], ...] = (),
    shipping: int = 0,
) -> int:
    """Tạo đơn của customer1 lúc `created_at` (UTC). `items`: (variant_id, số lượng, đơn giá)."""
    with conn.cursor() as cur:
        cur.execute("SELECT user_id FROM user WHERE username = 'customer1'")
        user_id = cur.fetchone()["user_id"]
        cur.execute(
            "INSERT INTO orders (user_id, recipient_name, shipping_address, contact_phone, subtotal, discount_amount, "
            "shipping_fee, total_amount, order_status, created_at) "
            "VALUES (%s, 'Người nhận', '1 Đường Test', '0900000000', "
            "%s, %s, %s, %s, %s, %s)",
            (user_id, total + discount - shipping, discount, shipping, total, order_status, created_at),
        )
        order_id = cur.lastrowid
        for variant_id, quantity, unit_price in items:
            cur.execute(
                "INSERT INTO order_item (order_id, variant_id, quantity, unit_price) VALUES (%s, %s, %s, %s)",
                (order_id, variant_id, quantity, unit_price),
            )
    return order_id


def _point(period: str, amount: int = 0, count: int = 0) -> dict:
    """Một kỳ của đơn không giảm giá, không phí giao hàng."""
    return {"period": period, "netRevenue": amount, "shippingFee": 0, "orderTotal": amount, "orderCount": count}


# ---- Phân quyền và tham số ----


def test_report_requires_admin_role(db_client):
    assert _get(db_client).status_code == 401
    for role in ("CUSTOMER", "STAFF"):
        login_as(db_client, role)
        assert _get(db_client).status_code == 403, role


@pytest.mark.parametrize(
    "overrides",
    [
        {"type": "BOGUS"},
        {"startDate": "2031-03-12", "endDate": "2031-03-08"},
        {"startDate": "2031-01-01", "endDate": "2032-01-02"},  # 367 ngày
        {"startDate": "không-phải-ngày"},
        {"groupBy": "WEEK"},
        {"limit": 0},
        {"limit": 51},
    ],
)
def test_report_rejects_invalid_params(db_client, overrides):
    login_as(db_client, "ADMIN")

    assert _get(db_client, **overrides).status_code == 400, overrides


def test_report_requires_all_main_params(db_client):
    login_as(db_client, "ADMIN")

    assert db_client.get(URL, params={"type": "TOP_PRODUCTS"}).status_code == 400


def test_report_accepts_366_days(db_client):
    login_as(db_client, "ADMIN")

    res = _get(db_client, startDate="2031-01-01", endDate="2032-01-01")

    assert res.status_code == 200
    assert len(res.json()["data"]["series"]) == 366


# ---- REVENUE_SUMMARY ----


def test_revenue_summary_counts_only_paid_orders_in_range(db_client, db_conn):
    _create_order(db_conn, "CONFIRMED", 90000, "2031-03-09 05:00:00", discount=10000)
    _create_order(db_conn, "SHIPPING", 200000, "2031-03-11 03:00:00")
    _create_order(db_conn, "DELIVERED", 300000, "2031-03-11 10:00:00")
    _create_order(db_conn, "PENDING", 999999, "2031-03-10 05:00:00")  # chưa thanh toán
    _create_order(db_conn, "CANCELLED", 888888, "2031-03-10 05:00:00")  # đã huỷ
    _create_order(db_conn, "CONFIRMED", 777777, "2031-03-13 05:00:00")  # ngoài khoảng
    login_as(db_client, "ADMIN")

    res = _get(db_client)

    assert res.status_code == 200
    body = res.json()
    assert (body["type"], body["startDate"], body["endDate"]) == ("REVENUE_SUMMARY", "2031-03-08", "2031-03-12")
    data = body["data"]
    assert data["netRevenue"] == data["orderTotal"] == 590000
    assert data["totalDiscount"] == 10000
    assert data["orderCount"] == 3
    assert data["averageOrderValue"] == 196667  # 590000 / 3, làm tròn
    assert data["series"] == [
        _point("2031-03-08"),
        _point("2031-03-09", 90000, 1),
        _point("2031-03-10"),
        _point("2031-03-11", 500000, 2),
        _point("2031-03-12"),
    ]


def test_revenue_summary_of_empty_range_is_all_zero(db_client):
    login_as(db_client, "ADMIN")

    data = _get(db_client, startDate="2031-05-01", endDate="2031-05-03").json()["data"]

    assert (data["netRevenue"], data["totalDiscount"], data["orderCount"], data["averageOrderValue"]) == (0, 0, 0, 0)
    assert [point["period"] for point in data["series"]] == ["2031-05-01", "2031-05-02", "2031-05-03"]
    assert all(point["netRevenue"] == 0 and point["orderCount"] == 0 for point in data["series"])


def test_days_follow_vietnam_time_zone(db_client, db_conn):
    # 16:59:59 UTC là 23:59:59 ngày 10/03 giờ Việt Nam; 17:00:00 UTC đã sang ngày 11/03
    _create_order(db_conn, "CONFIRMED", 10000, "2031-03-10 16:59:59")
    _create_order(db_conn, "CONFIRMED", 20000, "2031-03-10 17:00:00")
    login_as(db_client, "ADMIN")

    day_10 = _get(db_client, startDate="2031-03-10", endDate="2031-03-10").json()["data"]
    day_11 = _get(db_client, startDate="2031-03-11", endDate="2031-03-11").json()["data"]

    assert (day_10["orderCount"], day_10["netRevenue"]) == (1, 10000)
    assert (day_11["orderCount"], day_11["netRevenue"]) == (1, 20000)


def test_revenue_summary_grouped_by_month(db_client, db_conn):
    _create_order(db_conn, "CONFIRMED", 100000, "2031-01-15 05:00:00")
    _create_order(db_conn, "DELIVERED", 300000, "2031-03-20 05:00:00")
    login_as(db_client, "ADMIN")

    series = _get(db_client, startDate="2031-01-01", endDate="2031-03-31", groupBy="MONTH").json()["data"]["series"]

    assert series == [
        _point("2031-01", 100000, 1),
        _point("2031-02"),
        _point("2031-03", 300000, 1),
    ]


def test_month_series_crosses_new_year(db_client):
    login_as(db_client, "ADMIN")

    series = _get(db_client, startDate="2030-11-15", endDate="2031-02-15", groupBy="MONTH").json()["data"]["series"]

    assert [point["period"] for point in series] == ["2030-11", "2030-12", "2031-01", "2031-02"]


# ---- TOP_PRODUCTS ----


def test_top_products_sorted_by_quantity_then_revenue(db_client, db_conn):
    a, b, c = _products(db_conn)[:3]
    _create_order(
        db_conn,
        "CONFIRMED",
        1,
        "2031-03-09 05:00:00",
        items=((a["variant_id"], 5, 100000), (b["variant_id"], 3, 100000), (c["variant_id"], 3, 150000)),
    )
    _create_order(db_conn, "CANCELLED", 1, "2031-03-09 05:00:00", items=((b["variant_id"], 50, 100000),))
    login_as(db_client, "ADMIN")

    rows = _get(db_client, type="TOP_PRODUCTS").json()["data"]

    assert [row["productId"] for row in rows] == [a["product_id"], c["product_id"], b["product_id"]]
    assert rows[0] == {
        "productId": a["product_id"],
        "productName": rows[0]["productName"],
        "quantitySold": 5,
        "netRevenue": 500000,
    }
    assert rows[0]["productName"]
    assert (rows[1]["quantitySold"], rows[1]["netRevenue"]) == (3, 450000)  # đơn đã huỷ không tính
    limited = _get(db_client, type="TOP_PRODUCTS", limit=2).json()["data"]
    assert [row["productId"] for row in limited] == [a["product_id"], c["product_id"]]


def test_top_products_of_empty_range(db_client):
    login_as(db_client, "ADMIN")

    res = _get(db_client, type="TOP_PRODUCTS", startDate="2031-05-01", endDate="2031-05-03")

    assert res.status_code == 200
    assert res.json()["data"] == []


# ---- CATEGORY_BREAKDOWN ----


def test_category_breakdown_shares(db_client, db_conn):
    products = _products(db_conn)
    first = products[0]
    other = next(p for p in products if p["category_id"] != first["category_id"])
    _create_order(
        db_conn,
        "DELIVERED",
        1,
        "2031-03-09 05:00:00",
        items=((first["variant_id"], 3, 100000), (other["variant_id"], 1, 100000)),
    )
    _create_order(db_conn, "PENDING", 1, "2031-03-09 05:00:00", items=((other["variant_id"], 9, 100000),))
    login_as(db_client, "ADMIN")

    rows = _get(db_client, type="CATEGORY_BREAKDOWN").json()["data"]

    assert [row["categoryId"] for row in rows] == [first["category_id"], other["category_id"]]
    assert [row["netRevenue"] for row in rows] == [300000, 100000]
    assert [row["quantitySold"] for row in rows] == [3, 1]
    assert [row["sharePercent"] for row in rows] == [75.0, 25.0]
    assert all(row["categoryName"] for row in rows)


# ---- Doanh thu thuần, phí giao hàng và phân bổ giảm giá ----


def _two_categories(conn: Connection) -> tuple[dict, dict]:
    products = _products(conn)
    return products[0], next(p for p in products if p["category_id"] != products[0]["category_id"])


def _data(client, report_type: str):
    return _get(client, type=report_type, limit=50).json()["data"]


def test_discount_and_shipping_are_reported_separately(db_client, db_conn):
    shirt, trousers = _two_categories(db_conn)
    _create_order(
        db_conn,
        "CONFIRMED",
        120000,
        "2031-03-09 05:00:00",
        discount=10000,
        shipping=30000,
        items=((shirt["variant_id"], 1, 60000), (trousers["variant_id"], 1, 40000)),
    )
    login_as(db_client, "ADMIN")

    summary = _data(db_client, "REVENUE_SUMMARY")
    assert (summary["netRevenue"], summary["shippingFee"], summary["orderTotal"]) == (90000, 30000, 120000)
    assert summary["averageOrderValue"] == 90000
    for report_type, key, id_key in (
        ("TOP_PRODUCTS", "productId", "product_id"),
        ("CATEGORY_BREAKDOWN", "categoryId", "category_id"),
    ):
        net = {row[key]: row["netRevenue"] for row in _data(db_client, report_type)}
        assert net == {shirt[id_key]: 54000, trousers[id_key]: 36000}
        assert sum(net.values()) == summary["netRevenue"]


@pytest.mark.parametrize(
    ("discount", "grosses", "expected"),
    [
        (2, [100, 100, 100], [1, 1, 0]),  # phần lẻ bằng nhau: order_item_id nhỏ hơn trước
        (10, [100, 200], [3, 7]),  # đồng dư cho dòng có phần lẻ lớn hơn
        (0, [100, 200], [0, 0]),
        (300, [100, 200], [100, 200]),  # giảm hết tiền hàng
        (0, [0, 0], [0, 0]),
    ],
)
def test_allocate_discount(discount, grosses, expected):
    assert report_service.allocate_discount(discount, grosses) == expected


def test_fully_discounted_orders_have_zero_share(db_client, db_conn):
    first, other = _two_categories(db_conn)
    _create_order(
        db_conn,
        "CONFIRMED",
        30000,
        "2031-03-09 05:00:00",
        discount=200000,
        shipping=30000,
        items=((first["variant_id"], 1, 100000), (other["variant_id"], 1, 100000)),
    )
    login_as(db_client, "ADMIN")

    summary = _data(db_client, "REVENUE_SUMMARY")
    rows = _data(db_client, "CATEGORY_BREAKDOWN")

    assert (summary["netRevenue"], summary["orderTotal"]) == (0, 30000)
    assert [(row["netRevenue"], row["sharePercent"]) for row in rows] == [(0, 0.0), (0, 0.0)]
