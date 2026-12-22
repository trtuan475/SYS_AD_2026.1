"""API integration tests cho U6/U7/U8/A3; chạy với MySQL seed thật."""

from tests.helpers import login_as


def _available_variant(conn):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT pv.variant_id FROM product_variant pv "
            "JOIN product p ON p.product_id=pv.product_id "
            "JOIN inventory i ON i.variant_id=pv.variant_id "
            "WHERE p.status='ACTIVE' AND i.quantity-i.reserved_quantity>=2 "
            "AND NOT EXISTS (SELECT 1 FROM shopping_cart c JOIN user u ON u.user_id=c.user_id "
            "JOIN cart_item ci ON ci.cart_id=c.cart_id WHERE u.username='customer1' "
            "AND ci.variant_id=pv.variant_id) "
            "ORDER BY pv.variant_id LIMIT 1"
        )
        row = cur.fetchone()
    assert row, "Catalog seed cần có ít nhất một variant ACTIVE còn hàng"
    return int(row["variant_id"])


def _add_activity_count(conn, variant_id):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT COUNT(*) AS total FROM customer_activity a "
            "JOIN user u ON u.user_id = a.user_id "
            "JOIN product_variant v ON v.product_id = a.product_id "
            "WHERE u.username = 'customer1' AND v.variant_id = %s "
            "AND a.activity_type = 'ADD_TO_CART' AND a.visitor_id IS NULL",
            (variant_id,),
        )
        return cur.fetchone()["total"]


def test_u6_cart_api_returns_camel_case_and_mutates_cart(db_client, db_conn):
    login_as(db_client, "CUSTOMER")
    variant_id = _available_variant(db_conn)
    activities_before = _add_activity_count(db_conn, variant_id)

    response = db_client.post("/api/v1/cart/items", json={"variantId": variant_id, "quantity": 1})
    assert response.status_code == 201, response.text
    body = response.json()
    assert "cartId" in body and "cart_id" not in body
    assert body["items"]
    item = next(item for item in body["items"] if item["variantId"] == variant_id)
    assert "cartItemId" in item and "unitPrice" in item and "lineTotal" in item
    assert _add_activity_count(db_conn, variant_id) == activities_before + 1

    response = db_client.patch(
        f"/api/v1/cart/items/{item['cartItemId']}",
        json={"quantity": 2},
    )
    assert response.status_code == 200, response.text
    assert next(x for x in response.json()["items"] if x["variantId"] == variant_id)["quantity"] == 2

    response = db_client.delete(f"/api/v1/cart/items/{item['cartItemId']}")
    assert response.status_code == 200, response.text
    assert all(x["cartItemId"] != item["cartItemId"] for x in response.json()["items"])
    assert _add_activity_count(db_conn, variant_id) == activities_before + 1


def test_u7_payment_status_api_returns_openapi_fields(db_client, db_conn):
    login_as(db_client, "CUSTOMER")
    with db_conn.cursor() as cur:
        cur.execute(
            "SELECT p.merchant_transaction_ref FROM payment p "
            "JOIN orders o ON o.order_id=p.order_id "
            "JOIN user u ON u.user_id=o.user_id "
            "WHERE u.username='customer1' ORDER BY p.payment_id DESC LIMIT 1"
        )
        row = cur.fetchone()
    assert row, "Order seed phải tạo ít nhất một payment cho customer1"

    response = db_client.get(f"/api/v1/payments/{row['merchant_transaction_ref']}/status")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["merchantTransactionRef"] == row["merchant_transaction_ref"]
    assert body["paymentStatus"] in {"PENDING", "SUCCESS", "FAILED"}
    assert body["orderStatus"] in {"PENDING", "CONFIRMED", "SHIPPING", "DELIVERED", "CANCELLED"}
    assert "payment_status" not in body


def test_u8_order_list_response_matches_openapi(db_client):
    login_as(db_client, "CUSTOMER")
    response = db_client.get("/api/v1/orders")
    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body) == {"items", "meta"}
    assert set(body["meta"]) == {"page", "limit", "total"}
    if body["items"]:
        assert "orderId" in body["items"][0]
        assert "order_id" not in body["items"][0]
        assert "createdAt" in body["items"][0]


def test_a3_staff_can_list_orders_and_customer_is_forbidden(db_client):
    login_as(db_client, "STAFF")
    response = db_client.get("/api/v1/admin/orders")
    assert response.status_code == 200, response.text
    assert "items" in response.json() and "meta" in response.json()

    db_client.cookies.clear()
    login_as(db_client, "CUSTOMER")
    response = db_client.patch("/api/v1/admin/orders/900001/status", json={"status": "SHIPPING"})
    assert response.status_code == 403, response.text
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_c4_has_delivered_purchase_for_seeded_product(db_client, db_conn):
    from app.services.order_service import has_delivered_purchase

    user = login_as(db_client, "CUSTOMER")
    with db_conn.cursor() as cur:
        cur.execute(
            "SELECT pv.product_id FROM orders o JOIN order_item oi ON oi.order_id=o.order_id "
            "JOIN product_variant pv ON pv.variant_id=oi.variant_id "
            "WHERE o.order_id=900004 AND o.user_id=%s",
            (user["userId"],),
        )
        row = cur.fetchone()
    assert row, "Seed phải có đơn DELIVERED 900004 của customer1"
    assert has_delivered_purchase(db_conn, user["userId"], int(row["product_id"])) is True
