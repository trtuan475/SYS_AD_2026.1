import secrets
from datetime import UTC, datetime, timedelta

from app.config import settings
from app.db import transaction
from app.errors import AppError
from app.models import checkout_model as model
from app.services import inventory_service, payment_gateways


def _promotion(conn, code, subtotal, rows):
    if not code:
        return None, 0
    # Promotion is valid only when all products in the cart are eligible.
    ids = []
    with conn.cursor() as cur:
        cur.execute(
            "SELECT DISTINCT pv.product_id FROM product_variant pv WHERE pv.variant_id IN ("
            + ",".join(["%s"] * len(rows))
            + ")",
            tuple(r["variant_id"] for r in rows),
        )
        ids = [int(r["product_id"]) for r in cur.fetchall()]
    p = model.promotion_for_checkout(conn, code, subtotal, ids)
    if not p:
        raise AppError(
            400, "INVALID_PROMOTION", "Mã giảm giá không hợp lệ, chưa có hiệu lực hoặc không áp dụng cho giỏ hàng"
        )
    return p["promotion_id"], p["discount"]


def create_order(conn, user_id, data):
    rows = model.get_cart_rows_for_checkout(conn, user_id)
    if not rows:
        raise AppError(400, "EMPTY_CART", "Giỏ hàng đang trống")
    items = [{"variant_id": int(r["variant_id"]), "quantity": int(r["quantity"])} for r in rows]
    subtotal = sum(int(r["quantity"]) * int(r["unit_price"]) for r in rows)
    promotion_id, discount = _promotion(conn, data.get("promotion_code"), subtotal, rows)
    shipping = 30000 if subtotal - discount < 500000 else 0
    total = max(0, subtotal - discount + shipping)
    expires = datetime.now(UTC).replace(tzinfo=None) + timedelta(minutes=settings.order_expire_minutes)
    try:
        inventory_service.reserve_stock(conn, items)
        order_id = model.create_order_rows(
            conn, user_id, data, promotion_id, subtotal, discount, shipping, total, expires
        )
        ref = f"SHOP{order_id}{secrets.token_hex(5).upper()}"
        request_id = secrets.token_hex(16)
        payment_id = model.create_payment(
            conn, order_id, data["payment_method"], total, ref, request_id if data["payment_method"] == "MOMO" else None
        )
        # Xoá giỏ chỉ sau khi order + payment được lưu thành công.
        model.clear_cart(conn, user_id)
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
            "UPDATE payment SET payment_status='FAILED',provider_response_code=%s,provider_message=%s" \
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
                "SELECT order_id FROM orders WHERE order_status='PENDING' AND expires_at<=UTC_TIMESTAMP()" \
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
    # IPN trùng: nếu payment SUCCESS thì tuyệt đối không chốt kho lần hai.
    with conn.cursor() as cur:
        cur.execute("SELECT payment_status FROM payment WHERE payment_id=%s FOR UPDATE", (payment["payment_id"],))
        current = cur.fetchone()
        if not current or current["payment_status"] == "SUCCESS":
            return "DUPLICATE"
        if payment["order_status"] != "PENDING":
            model.update_payment_result(
                conn, payment["payment_id"], "FAILED", code or "LATE", "Order is no longer pending", provider_ref
            )
            return "LATE"
        if payment["expires_at"] and payment["expires_at"] <= datetime.now(UTC).replace(tzinfo=None):
            items = model.order_items_stock(conn, int(payment["order_id"]))
            inventory_service.release_stock(conn, items)
            model.mark_order_status(conn, int(payment["order_id"]), "CANCELLED")
            model.update_payment_result(
                conn,
                payment["payment_id"],
                "FAILED",
                code or "LATE",
                "Payment arrived after order expiry",
                provider_ref,
            )
            return "LATE"
        items = model.order_items_stock(conn, int(payment["order_id"]))
        inventory_service.commit_stock(conn, items)
        model.update_payment_result(conn, payment["payment_id"], "SUCCESS", code, message, provider_ref)
        model.mark_order_status(conn, int(payment["order_id"]), "CONFIRMED")
        cur.execute(
            "INSERT INTO shipment(order_id,delivery_status) VALUES(%s,'PREPARING') ON DUPLICATE KEY UPDATE" \
            " order_id=VALUES(order_id)",
            (payment["order_id"],),
        )
        cur.execute(
            "UPDATE payment SET payment_status='FAILED',provider_response_code='OTHER_PAYMENT_SUCCEEDED'," \
            "provider_message='Another payment attempt succeeded' WHERE order_id=%s AND payment_id<>%s" \
            " AND payment_status='PENDING'",
            (payment["order_id"], payment["payment_id"]),
        )
    return "SUCCESS"
