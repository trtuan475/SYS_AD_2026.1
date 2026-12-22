import pytest

from tests.helpers import login_as

ORDER_URL = "/api/v1/admin/orders/900003"
SHIPMENT_URL = f"{ORDER_URL}/shipment"


def test_shipment_requires_staff_or_admin(db_client):
    assert db_client.patch(SHIPMENT_URL, json={"carrier": "VNPost"}).status_code == 401
    login_as(db_client, "CUSTOMER")
    assert db_client.patch(SHIPMENT_URL, json={"carrier": "VNPost"}).status_code == 403


@pytest.mark.parametrize("order_id", [900002, 999999999])
def test_shipment_endpoint_does_not_create_missing_shipments(db_client, order_id):
    login_as(db_client, "STAFF")
    response = db_client.patch(f"/api/v1/admin/orders/{order_id}/shipment", json={"carrier": "VNPost"})
    assert response.status_code == 404


def test_staff_can_patch_tracking_and_customer_can_read_it(db_client):
    login_as(db_client, "STAFF")
    original = db_client.get(ORDER_URL).json()["shipment"]
    response = db_client.patch(
        SHIPMENT_URL,
        json={"carrier": "VNPost", "deliveryStatus": "IN_TRANSIT", "estimatedDelivery": "2031-03-04T10:30:00+07:00"},
    )
    assert response.status_code == 200, response.text
    shipment = response.json()
    assert shipment["carrier"] == "VNPost"
    assert shipment["trackingNumber"] == original["trackingNumber"]
    assert shipment["shippedAt"] == original["shippedAt"]
    assert shipment["estimatedDelivery"] == "2031-03-04T03:30:00Z"
    assert shipment["deliveryStatus"] == "IN_TRANSIT"

    login_as(db_client, "CUSTOMER")
    tracking = db_client.get("/api/v1/orders/900003/tracking").json()
    assert tracking["shipment"] == shipment
    assert tracking["order"]["orderStatus"] == "SHIPPING"


def test_admin_can_confirm_delivery_and_retry_without_resetting_timestamp(db_client, db_conn):
    login_as(db_client, "ADMIN")
    assert db_client.patch(SHIPMENT_URL, json={"deliveryStatus": "LOST"}).status_code == 400
    response = db_client.patch(SHIPMENT_URL, json={"deliveryStatus": "DELIVERED"})
    assert response.status_code == 200, response.text
    assert response.json()["deliveredAt"]

    # Simulate a retry well after the first confirmation without waiting in the test.
    with db_conn.cursor() as cursor:
        cursor.execute("UPDATE shipment SET delivered_at='2030-01-02 08:00:00' WHERE order_id=900003")
    retry = db_client.patch(SHIPMENT_URL, json={"deliveryStatus": "DELIVERED", "trackingNumber": None})
    assert retry.status_code == 200, retry.text
    assert retry.json()["deliveredAt"] == "2030-01-02T08:00:00Z"
    assert retry.json()["trackingNumber"] is None
    assert db_client.patch(SHIPMENT_URL, json={"deliveryStatus": "IN_TRANSIT"}).status_code == 409
    order = db_client.get(ORDER_URL).json()
    assert order["orderStatus"] == order["shipment"]["deliveryStatus"] == "DELIVERED"
