import secrets
from datetime import UTC, datetime, timedelta

from app.config import settings
from app.db import transaction
from app.errors import AppError
from app.models import checkout_model as model
from app.services import cart_service, inventory_service, payment_gateways, promotion_service


def create_order(conn, user_id, data):
    cart_items = cart_service.get_cart_items(conn, user_id)
    if not cart_items:
        raise AppError(400, "EMPTY_CART", "Giỏ hàng đang trống")
    stock_items = [{"variant_id": int(item["variant_id"]), "quantity": int(item["quantity"])} for item in cart_items]
    subtotal = sum(int(item["quantity"]) * int(item["unit_price"]) for item in cart_items)
    promotion_id, discount = None, 0
    promotion_code = data.get("promotion_code")
    if promotion_code:
        promotion = promotion_service.validate_promotion(conn, promotion_code, cart_items, subtotal)
        promotion_id = int(promotion["promotion_id"])
        discount = int(promotion["discount_amount"])
    shipping = 30000 if subtotal - discount < 500000 else 0
    total = max(0, subtotal - discount + shipping)
    expires = datetime.now(UTC).replace(tzinfo=None) + timedelta(minutes=settings.order_expire_minutes)
    try:
        inventory_service.reserve_stock(conn, stock_items)
        order_id = model.create_order_rows(
            conn, user_id, data, promotion_id, subtotal, discount, shipping, total, expires, cart_items
        )
        ref = f"SHOP{order_id}{secrets.token_hex(5).upper()}"
        request_id = secrets.token_hex(16)
        payment_id = model.create_payment(
            conn, order_id, data["payment_method"], total, ref, request_id if data["payment_method"] == "MOMO" else None
        )
        # Keep the cart unchanged until a verified successful payment IPN.
    except Exception:
        raise
    return order_id, payment_id, ref, total


def cancel_pending(conn, order_id, reason="CUSTOMER_CANCELLED"):
    with conn.cursor() as cur:
        cur.execute("SELECT order_status FROM orders WHERE order_id=%s FOR UPDATE", (order_id,))
        row = cur.fetchone()
        if not row:
            raise AppError(404, "NOT_FOUND", "Không tìm thấy đơn hàng")
        if row["order_status"] == "CANCELLED":
            return
        if row["order_status"] != "PENDING":
            raise AppError(409, "ORDER_NOT_CANCELLABLE", "Chỉ huỷ được đơn PENDING")
        items = model.order_items_stock(conn, order_id)
        inventory_service.release_stock(conn, items)
        cur.execute(
            "UPDATE payment SET payment_status='FAILED',provider_response_code=%s,provider_message=%s"
            " WHERE order_id=%s AND payment_status='PENDING'",
            (reason, reason, order_id),
        )
        model.mark_order_status(conn, order_id, "CANCELLED")


def expire_pending_orders(conn):
    # Lock selection and state changes in the SAME transaction. SKIP LOCKED
    # lets multiple Uvicorn workers run this job without processing one order twice.
    expired = []
    with transaction(conn):
        with conn.cursor() as cur:
            cur.execute(
                "SELECT order_id FROM orders WHERE order_status='PENDING' AND expires_at<=UTC_TIMESTAMP()"
                " ORDER BY expires_at LIMIT 100 FOR UPDATE SKIP LOCKED"
            )
            expired = [int(r["order_id"]) for r in cur.fetchall()]
        for oid in expired:
            try:
                cancel_pending(conn, oid, "PAYMENT_TIMEOUT")
            except AppError:
                continue
    return len(expired)


def payment_url(conn, order_id, payment_id, ref, gateway, amount):
    info = f"Thanh toan don hang {order_id}"
    if gateway == "VNPAY":
        return payment_gateways.vnpay_create_url(ref, amount, info)
    # Request ID đã được ghi DB trước khi gọi provider.
    with conn.cursor() as cur:
        cur.execute("SELECT provider_request_id FROM payment WHERE payment_id=%s", (payment_id,))
        rid = cur.fetchone()["provider_request_id"]
    import asyncio

    return asyncio.run(payment_gateways.momo_create(ref, rid, amount, info))


def process_payment_success(conn, payment, provider_ref, code, message):
    """Apply a verified success IPN idempotently.

    A late success is stored as SUCCESS for reconciliation, but it never
    revives a cancelled/expired order or commits reserved stock.
    """
    payment_id = int(payment["payment_id"])
    order_id = int(payment["order_id"])
    with conn.cursor() as cur:
        cur.execute(
            "SELECT payment_status FROM payment WHERE payment_id=%s FOR UPDATE",
            (payment_id,),
        )
        current = cur.fetchone()
        if not current or current["payment_status"] == "SUCCESS":
            return "DUPLICATE"

        now = datetime.now(UTC).replace(tzinfo=None)
        expired = payment.get("expires_at") is not None and payment["expires_at"] <= now
        if payment["order_status"] != "PENDING" or expired:
            if payment["order_status"] == "PENDING" and expired:
                items = model.order_items_stock(conn, order_id)
                inventory_service.release_stock(conn, items)
                model.mark_order_status(conn, order_id, "CANCELLED")
                cur.execute(
                    "UPDATE payment SET payment_status='FAILED',"
                    "provider_response_code='PAYMENT_TIMEOUT',"
                    "provider_message='Order expired before payment confirmation' "
                    "WHERE order_id=%s AND payment_id<>%s AND payment_status='PENDING'",
                    (order_id, payment_id),
                )

            model.update_payment_result(
                conn,
                payment_id,
                "SUCCESS",
                code or "LATE_SUCCESS",
                "Late payment success; manual reconciliation required",
                provider_ref,
            )
            return "LATE"

        user_id = int(payment["user_id"])
        items = model.order_items_stock(conn, order_id)
        inventory_service.commit_stock(conn, items)
        model.update_payment_result(conn, payment_id, "SUCCESS", code, message, provider_ref)
        model.mark_order_status(conn, order_id, "CONFIRMED")
        model.clear_purchased_items(conn, user_id, items)
        model.record_purchase_activity(conn, user_id, order_id)

        cur.execute(
            "INSERT INTO shipment(order_id,delivery_status) VALUES(%s,'PREPARING') "
            "ON DUPLICATE KEY UPDATE order_id=VALUES(order_id)",
            (order_id,),
        )
        cur.execute(
            "UPDATE payment SET payment_status='FAILED',"
            "provider_response_code='OTHER_PAYMENT_SUCCEEDED',"
            "provider_message='Another payment attempt succeeded' "
            "WHERE order_id=%s AND payment_id<>%s AND payment_status='PENDING'",
            (order_id, payment_id),
        )
    return "SUCCESS"


def has_delivered_purchase(conn, user_id, product_id):
    """C4: kiểm tra khách đã mua và nhận sản phẩm thành công."""
    return model.has_delivered_purchase(conn, user_id, product_id)
