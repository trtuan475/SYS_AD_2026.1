"""Test API đánh giá sản phẩm (U9): /products/{id}/reviews, /reviews, /reviews/eligibility.

Dùng `db_client` (tests/conftest.py): mọi dữ liệu tạo trong test được ROLLBACK sau khi chạy.
Cần seed Auth (customer1, staff1, admin1) và seed Catalog (sản phẩm có biến thể).
"""

from itertools import count

import pytest
from pymysql.connections import Connection

from tests.helpers import SEED_PASSWORD, login_as

_unique = count(1)


def _one(conn: Connection, sql: str, params: tuple = ()) -> dict:
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def _user_id(conn: Connection, username: str) -> int:
    return _one(conn, "SELECT user_id FROM user WHERE username = %s", (username,))["user_id"]


def _product_with_variant(conn: Connection, skip: int = 0) -> tuple[int, int]:
    """(product_id, variant_id) của sản phẩm thứ `skip + 1` có biến thể và chưa có review nào,
    để các test đếm review không phụ thuộc dữ liệu seed."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.product_id, MIN(v.variant_id) AS variant_id FROM product p "
            "JOIN product_variant v ON v.product_id = p.product_id "
            "WHERE NOT EXISTS (SELECT 1 FROM review r WHERE r.product_id = p.product_id) "
            "GROUP BY p.product_id ORDER BY p.product_id LIMIT 1 OFFSET %s",
            (skip,),
        )
        row = cur.fetchone()
    assert row is not None, (
        "DB chưa có sản phẩm kèm biến thể: chạy `python -m app.dbtool seed` (seed Catalog) rồi chạy lại test"
    )
    return row["product_id"], row["variant_id"]


def _create_order(conn: Connection, user_id: int, variant_id: int, order_status: str) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO orders (user_id, recipient_name, shipping_address, contact_phone, subtotal, total_amount, "
            "order_status) VALUES (%s, 'Người nhận', '1 Đường Test', '0900000000', 100000, 100000, %s)",
            (user_id, order_status),
        )
        order_id = cur.lastrowid
        cur.execute(
            "INSERT INTO order_item (order_id, variant_id, quantity, unit_price) VALUES (%s, %s, 1, 100000)",
            (order_id, variant_id),
        )
    return order_id


def _create_user(conn: Connection) -> int:
    n = next(_unique)
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO user (username, email, password_hash) VALUES (%s, %s, 'x')",
            (f"rv_user_{n}", f"rv_user_{n}@example.com"),
        )
        return cur.lastrowid


def _add_review(conn: Connection, user_id: int, product_id: int, rating: int, status: str = "APPROVED") -> None:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO review (user_id, product_id, rating, comment, status) VALUES (%s, %s, %s, 'ok', %s)",
            (user_id, product_id, rating, status),
        )


def _review_count(conn: Connection, user_id: int, product_id: int) -> int:
    row = _one(
        conn,
        "SELECT COUNT(*) AS total FROM review WHERE user_id = %s AND product_id = %s",
        (user_id, product_id),
    )
    return row["total"]


def _login_new_customer(client, conn: Connection) -> int:
    """Tạo một khách mới (chưa có đơn hay review nào) và đăng nhập bằng khách đó; trả user_id.

    Dùng thay customer1: seed Order có đơn DELIVERED của customer1, nên customer1 đã đủ điều kiện
    đánh giá một số sản phẩm. Khách mới dùng chung mật khẩu seed vì sao chép password_hash của customer1.
    """
    username = f"rv_customer_{next(_unique)}"
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO user (username, email, password_hash, full_name, role, status) "
            "SELECT %s, %s, password_hash, 'Khách thử', 'CUSTOMER', 'ACTIVE' FROM user WHERE username = 'customer1'",
            (username, f"{username}@example.com"),
        )
        user_id = cur.lastrowid
    res = client.post("/api/v1/auth/login", json={"identifier": username, "password": SEED_PASSWORD})
    assert res.status_code == 200, res.text
    return user_id


def _error_code(res) -> str:
    return res.json()["error"]["code"]


# ---- GET /products/{id}/reviews (công khai) ----


def test_list_reviews_of_product_without_reviews(db_client, db_conn):
    product_id, _ = _product_with_variant(db_conn)

    res = db_client.get(f"/api/v1/products/{product_id}/reviews")

    assert res.status_code == 200
    assert res.json() == {
        "items": [],
        "summary": {
            "averageRating": 0.0,
            "totalReviews": 0,
            "ratingCounts": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0},
        },
        "meta": {"page": 1, "limit": 20, "total": 0},
    }


def test_list_reviews_summary_pagination_and_privacy(db_client, db_conn):
    product_id, _ = _product_with_variant(db_conn)
    for rating in [3] * 2 + [4] * 4 + [5] * 6:  # 12 review APPROVED: trung bình 4,3
        _add_review(db_conn, _create_user(db_conn), product_id, rating)
    _add_review(db_conn, _create_user(db_conn), product_id, 1, status="REJECTED")  # không hiển thị

    page1 = db_client.get(f"/api/v1/products/{product_id}/reviews", params={"limit": 10}).json()
    page2 = db_client.get(f"/api/v1/products/{product_id}/reviews", params={"limit": 10, "page": 2}).json()

    assert page1["summary"] == {
        "averageRating": 4.3,
        "totalReviews": 12,
        "ratingCounts": {"1": 0, "2": 0, "3": 2, "4": 4, "5": 6},
    }
    assert page1["meta"] == {"page": 1, "limit": 10, "total": 12}
    assert len(page1["items"]) == 10
    assert len(page2["items"]) == 2
    ids = [item["reviewId"] for item in page1["items"] + page2["items"]]
    assert ids == sorted(ids, reverse=True)  # mới nhất trước
    for item in page1["items"]:
        assert set(item) == {"reviewId", "productId", "rating", "comment", "authorName", "createdAt"}


def test_list_reviews_of_unknown_product(db_client):
    res = db_client.get("/api/v1/products/999999999/reviews")

    assert res.status_code == 404
    assert _error_code(res) == "NOT_FOUND"


# ---- POST /reviews ----


def test_submit_review_happy_path(db_client, db_conn):
    product_id, variant_id = _product_with_variant(db_conn)
    customer_id = _login_new_customer(db_client, db_conn)
    _create_order(db_conn, customer_id, variant_id, "DELIVERED")

    res = db_client.post("/api/v1/reviews", json={"productId": product_id, "rating": 4, "comment": "Vải đẹp"})

    assert res.status_code == 201
    review = res.json()["review"]
    assert review["productId"] == product_id
    assert review["rating"] == 4
    assert review["comment"] == "Vải đẹp"
    assert review["authorName"]
    assert "email" not in review and "userId" not in review
    row = _one(db_conn, "SELECT status FROM review WHERE review_id = %s", (review["reviewId"],))
    assert row["status"] == "APPROVED"
    listed = db_client.get(f"/api/v1/products/{product_id}/reviews").json()
    assert [item["reviewId"] for item in listed["items"]] == [review["reviewId"]]


def test_submit_review_requires_delivered_order(db_client, db_conn):
    product_id, variant_id = _product_with_variant(db_conn)
    customer_id = _login_new_customer(db_client, db_conn)
    _create_order(db_conn, customer_id, variant_id, "SHIPPING")

    res = db_client.post("/api/v1/reviews", json={"productId": product_id, "rating": 5})

    assert res.status_code == 409
    assert _error_code(res) == "REVIEW_NOT_ELIGIBLE"
    assert _review_count(db_conn, customer_id, product_id) == 0


def test_submit_review_twice_is_rejected(db_client, db_conn):
    product_id, variant_id = _product_with_variant(db_conn)
    customer_id = _login_new_customer(db_client, db_conn)
    _create_order(db_conn, customer_id, variant_id, "DELIVERED")
    first = db_client.post("/api/v1/reviews", json={"productId": product_id, "rating": 5})
    assert first.status_code == 201

    second = db_client.post("/api/v1/reviews", json={"productId": product_id, "rating": 1})

    assert second.status_code == 409
    assert _error_code(second) == "REVIEW_ALREADY_EXISTS"
    assert _review_count(db_conn, customer_id, product_id) == 1


def test_submit_review_validates_input(db_client, db_conn):
    product_id, variant_id = _product_with_variant(db_conn)
    customer_id = _login_new_customer(db_client, db_conn)
    _create_order(db_conn, customer_id, variant_id, "DELIVERED")

    bad_bodies = [
        {"productId": product_id, "rating": 0},
        {"productId": product_id, "rating": 6},
        {"productId": product_id},
        {"productId": product_id, "rating": 5, "comment": "a" * 1001},
    ]
    for body in bad_bodies:
        assert db_client.post("/api/v1/reviews", json=body).status_code == 400, body
    assert _review_count(db_conn, customer_id, product_id) == 0


def test_submit_review_strips_html_from_comment(db_client, db_conn):
    product_id, variant_id = _product_with_variant(db_conn)
    customer_id = _login_new_customer(db_client, db_conn)
    _create_order(db_conn, customer_id, variant_id, "DELIVERED")

    res = db_client.post(
        "/api/v1/reviews",
        json={"productId": product_id, "rating": 5, "comment": "<b>Đẹp</b><script>alert(1)</script>"},
    )

    assert res.status_code == 201
    assert res.json()["review"]["comment"] == "Đẹp"


@pytest.mark.parametrize(
    "comment",
    [
        "Giá <500k mà chất tốt >_<",
        "size M < size L > size S",
        "Yêu <3",
    ],
)
def test_submit_review_keeps_plain_text_with_angle_brackets(db_client, db_conn, comment):
    product_id, variant_id = _product_with_variant(db_conn)
    customer_id = _login_new_customer(db_client, db_conn)
    _create_order(db_conn, customer_id, variant_id, "DELIVERED")

    res = db_client.post("/api/v1/reviews", json={"productId": product_id, "rating": 5, "comment": comment})

    assert res.status_code == 201
    assert res.json()["review"]["comment"] == comment


def test_average_rating_rounds_half_up(db_client, db_conn):
    product_id, _ = _product_with_variant(db_conn)
    for rating in (5, 4, 4, 4):  # 17 / 4 = 4,25
        _add_review(db_conn, _create_user(db_conn), product_id, rating)

    summary = db_client.get(f"/api/v1/products/{product_id}/reviews").json()["summary"]

    assert summary["averageRating"] == 4.3


def test_submit_review_for_unknown_product(db_client, db_conn):
    _login_new_customer(db_client, db_conn)

    res = db_client.post("/api/v1/reviews", json={"productId": 999999999, "rating": 5})

    assert res.status_code == 404


def test_submit_review_requires_customer_role(db_client, db_conn):
    product_id, _ = _product_with_variant(db_conn)
    body = {"productId": product_id, "rating": 5}

    guest = db_client.post("/api/v1/reviews", json=body)
    assert guest.status_code == 401
    assert _error_code(guest) == "UNAUTHENTICATED"

    for role in ("STAFF", "ADMIN"):
        login_as(db_client, role)
        res = db_client.post("/api/v1/reviews", json=body)
        assert res.status_code == 403, role
        assert _error_code(res) == "FORBIDDEN"


# ---- GET /reviews/eligibility ----


def test_eligibility_of_delivered_order_then_already_reviewed(db_client, db_conn):
    product_id, variant_id = _product_with_variant(db_conn)
    customer_id = _login_new_customer(db_client, db_conn)
    order_id = _create_order(db_conn, customer_id, variant_id, "DELIVERED")

    before = db_client.get("/api/v1/reviews/eligibility", params={"orderId": order_id})
    assert before.status_code == 200
    assert before.json()["orderId"] == order_id
    [item] = before.json()["items"]
    assert item["productId"] == product_id
    assert item["canReview"] is True
    assert item["reason"] is None
    assert item["productName"]

    db_client.post("/api/v1/reviews", json={"productId": product_id, "rating": 5})
    after = db_client.get("/api/v1/reviews/eligibility", params={"orderId": order_id}).json()["items"][0]

    assert after["canReview"] is False
    assert after["reason"] == "ALREADY_REVIEWED"
    assert after["existingReview"]["rating"] == 5


def test_eligibility_of_order_not_yet_delivered(db_client, db_conn):
    _, variant_id = _product_with_variant(db_conn)
    customer_id = _login_new_customer(db_client, db_conn)
    order_id = _create_order(db_conn, customer_id, variant_id, "PENDING")

    [item] = db_client.get("/api/v1/reviews/eligibility", params={"orderId": order_id}).json()["items"]

    assert item["canReview"] is False
    assert item["reason"] == "ORDER_NOT_DELIVERED"
    assert item["existingReview"] is None


def test_eligibility_of_someone_elses_order_is_not_found(db_client, db_conn):
    _, variant_id = _product_with_variant(db_conn)
    _login_new_customer(db_client, db_conn)
    other_order = _create_order(db_conn, _user_id(db_conn, "admin1"), variant_id, "DELIVERED")

    res = db_client.get("/api/v1/reviews/eligibility", params={"orderId": other_order})

    assert res.status_code == 404


def test_eligibility_requires_customer_role(db_client):
    assert db_client.get("/api/v1/reviews/eligibility", params={"orderId": 1}).status_code == 401
    login_as(db_client, "STAFF")
    assert db_client.get("/api/v1/reviews/eligibility", params={"orderId": 1}).status_code == 403
