from uuid import UUID, uuid4

import pytest

from app.services.activity_service import record_activity
from tests.helpers import login_as


def _category(conn):
    with conn.cursor() as cur:
        cur.execute("INSERT INTO category (name) VALUES (%s)", (f"Test recommendations {uuid4()}",))
        return cur.lastrowid


def _product(conn, category_id, *, status="ACTIVE", available=True):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO product (category_id, name, base_price, status) VALUES (%s, 'Áo mẫu', 100000, %s)",
            (category_id, status),
        )
        product_id = cur.lastrowid
        cur.execute(
            "INSERT INTO product_variant (product_id, size, color, price) VALUES (%s, 'M', 'Xanh', 100000)",
            (product_id,),
        )
        cur.execute(
            "INSERT INTO inventory (variant_id, quantity, reserved_quantity) VALUES (%s, 1, %s)",
            (cur.lastrowid, 0 if available else 1),
        )
        return product_id


def _activities(conn, product_id):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT user_id, visitor_id, activity_type FROM customer_activity "
            "WHERE product_id = %s ORDER BY activity_id",
            (product_id,),
        )
        return list(cur.fetchall())


def _ids(resp):
    assert resp.status_code == 200, resp.text
    return [p["productId"] for p in resp.json()["items"]]


def test_guest_view_sets_cookie_and_personalizes(db_client, db_conn):
    category_id = _category(db_conn)
    viewed = _product(db_conn, category_id)
    related = _product(db_conn, category_id)

    res = db_client.post("/api/v1/activities", json={"productId": viewed, "activityType": "VIEW"})
    assert res.status_code == 204 and not res.content
    cookie = res.headers["set-cookie"].lower()
    assert all(flag in cookie for flag in ("httponly", "samesite=lax", "path=/", "max-age=31536000"))
    vid = db_client.cookies["vid"]
    assert UUID(vid).version == 4
    assert _activities(db_conn, viewed) == [{"user_id": None, "visitor_id": vid, "activity_type": "VIEW"}]

    recs = db_client.get("/api/v1/recommendations", params={"excludeProductId": viewed, "limit": 1})
    assert _ids(recs) == [related]
    assert recs.json()["source"] == "PERSONALIZED"
    assert recs.json()["items"][0]["inStock"] is True
    assert recs.headers["cache-control"] == "private, no-store"
    assert "set-cookie" not in recs.headers


@pytest.mark.parametrize("role", ["CUSTOMER", "STAFF", "ADMIN"])
def test_signed_in_view_uses_account_not_guest_cookie(db_client, db_conn, role):
    guest_category = _category(db_conn)
    guest_product = _product(db_conn, guest_category)
    account_category = _category(db_conn)
    account_product = _product(db_conn, account_category)
    vid = str(uuid4())
    db_client.cookies.set("vid", vid)
    record_activity(db_conn, None, vid, guest_product, "PURCHASE")
    user = login_as(db_client, role)
    res = db_client.post("/api/v1/activities", json={"productId": account_product, "activityType": "VIEW"})
    assert res.status_code == 204
    assert _activities(db_conn, account_product) == [
        {"user_id": user["userId"], "visitor_id": None, "activity_type": "VIEW"}
    ]
    recs = db_client.get("/api/v1/recommendations")
    assert guest_product not in _ids(recs)
    assert account_product in _ids(recs)
    assert recs.json()["source"] == "PERSONALIZED"


@pytest.mark.parametrize("event", ["ADD_TO_CART", "PURCHASE"])
def test_activity_endpoint_accepts_view_only(db_client, db_conn, event):
    product_id = _product(db_conn, _category(db_conn))
    res = db_client.post("/api/v1/activities", json={"productId": product_id, "activityType": event})
    assert res.status_code == 400
    assert _activities(db_conn, product_id) == []


def test_missing_product_and_missing_identity(db_client, db_conn):
    res = db_client.post("/api/v1/activities", json={"productId": 2**63 - 1, "activityType": "VIEW"})
    assert res.status_code == 404
    product_id = _product(db_conn, _category(db_conn))
    record_activity(db_conn, None, None, product_id, "VIEW")
    assert _activities(db_conn, product_id) == []


def test_personalization_weights_and_filters(db_client, db_conn):
    high = _category(db_conn)
    low = _category(db_conn)
    vid = str(uuid4())
    db_client.cookies.set("vid", vid)
    bought = _product(db_conn, high)
    first = _product(db_conn, high)
    second = _product(db_conn, low)
    inactive = _product(db_conn, high, status="INACTIVE")
    reserved = _product(db_conn, high, available=False)
    record_activity(db_conn, None, vid, bought, "PURCHASE")
    record_activity(db_conn, None, vid, second, "ADD_TO_CART")

    recs = db_client.get("/api/v1/recommendations", params={"limit": 5})
    assert _ids(recs) == [first, second]
    assert recs.json()["source"] == "PERSONALIZED"
    assert not {inactive, reserved, bought}.intersection(_ids(recs))


def test_fallback_uses_recent_popularity_and_rotates_invalid_cookie(db_client, db_conn):
    category_id = _category(db_conn)
    popular = _product(db_conn, category_id)
    stale = _product(db_conn, category_id)
    record_activity(db_conn, None, str(uuid4()), popular, "PURCHASE")
    with db_conn.cursor() as cur:
        cur.execute(
            "INSERT INTO customer_activity (visitor_id, product_id, activity_type, created_at) "
            "VALUES (%s, %s, 'PURCHASE', UTC_TIMESTAMP() - INTERVAL 100 DAY)",
            ("old-activity", stale),
        )
    db_client.cookies.set("vid", "old-activity", domain="testserver.local", path="/")
    recs = db_client.get("/api/v1/recommendations", params={"limit": 1})
    assert _ids(recs) == [popular]
    assert recs.json()["source"] == "BEST_SELLERS"
    assert UUID(recs.cookies["vid"]).version == 4


def test_invalid_recommendation_query(db_client):
    assert db_client.get("/api/v1/recommendations?limit=21").status_code == 400
    assert db_client.get("/api/v1/recommendations?excludeProductId=0").status_code == 400
