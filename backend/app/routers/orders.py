from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Query
from pymysql.connections import Connection

from app.db import get_conn, transaction
from app.dependencies.auth import CurrentUser, require_role
from app.errors import AppError
from app.models import checkout_model as model
from app.schemas.checkout import (
    CheckoutResponse,
    OrderCreate,
    OrderOut,
    OrderPage,
    OrderStatusUpdate,
    OrderTrackingResponse,
    OrderUpdate,
    PaymentRetry,
    PaymentRetryResponse,
    ShipmentOut,
    ShipmentUpdate,
)
from app.services import order_service

router = APIRouter(tags=["Orders"])
orders = APIRouter(prefix="/orders")
admin = APIRouter(prefix="/admin/orders")


@orders.post("", status_code=201, response_model=CheckoutResponse, response_model_by_alias=True)
def create_order(
    body: OrderCreate, user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)
):
    with transaction(conn):
        oid, pid, ref, amount = order_service.create_order(conn, user.user_id, body.model_dump())
    try:
        url = order_service.payment_url(conn, oid, pid, ref, body.payment_method, amount)
    except Exception as exc:
        with transaction(conn):
            order_service.cancel_pending(conn, oid, "PAYMENT_INIT_FAILED")
        raise AppError(502, "PAYMENT_PROVIDER_ERROR", str(exc)) from exc
    return {"order": model.get_order(conn, oid, user.user_id), "paymentUrl": url}


@orders.get("", response_model=OrderPage, response_model_by_alias=True)
def list_my_orders(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    user: CurrentUser = Depends(require_role("CUSTOMER")),
    conn: Connection = Depends(get_conn),
):
    data, total = model.list_orders(conn, user.user_id, page, limit)
    return {"items": data, "meta": {"page": page, "limit": limit, "total": total}}


@orders.get("/{order_id}", response_model=OrderOut, response_model_by_alias=True)
def get_my_order(
    order_id: int, user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)
):
    row = model.get_order(conn, order_id, user.user_id)
    if not row:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy đơn hàng")
    return row


@orders.patch("/{order_id}", response_model=OrderOut, response_model_by_alias=True)
def edit_pending_order(
    order_id: int,
    body: OrderUpdate,
    user: CurrentUser = Depends(require_role("CUSTOMER")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE orders SET recipient_name=%s,shipping_address=%s,contact_phone=%s,delivery_note=%s "
                "WHERE order_id=%s AND user_id=%s AND order_status='PENDING' AND expires_at>UTC_TIMESTAMP()",
                (
                    body.recipient_name,
                    body.shipping_address,
                    body.contact_phone,
                    body.delivery_note,
                    order_id,
                    user.user_id,
                ),
            )
            if cur.rowcount == 0:
                if not model.get_order(conn, order_id, user.user_id):
                    raise AppError(404, "NOT_FOUND", "Không tìm thấy đơn hàng")
                raise AppError(409, "ORDER_NOT_EDITABLE", "Chỉ cập nhật được đơn PENDING chưa hết hạn")
    return model.get_order(conn, order_id, user.user_id)


@orders.post("/{order_id}/cancel", response_model=OrderOut, response_model_by_alias=True)
def cancel_order(
    order_id: int, user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)
):
    row = model.get_order(conn, order_id, user.user_id)
    if not row:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy đơn hàng")
    with transaction(conn):
        order_service.cancel_pending(conn, order_id)
    return model.get_order(conn, order_id, user.user_id)


@orders.post(
    "/{order_id}/payment-retry",
    status_code=201,
    response_model=PaymentRetryResponse,
    response_model_by_alias=True,
)
def retry_payment(
    order_id: int,
    body: PaymentRetry,
    user: CurrentUser = Depends(require_role("CUSTOMER")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        row = model.get_order(conn, order_id, user.user_id)
        if not row:
            raise AppError(404, "NOT_FOUND", "Không tìm thấy đơn hàng")
        if row["order_status"] != "PENDING" or not row["expires_at"] or row["expires_at"] <= datetime.now(UTC):
            raise AppError(409, "ORDER_NOT_PAYABLE", "Đơn hàng không còn trong thời gian thanh toán")
        import secrets

        ref = f"SHOP{order_id}{secrets.token_hex(5).upper()}"
        rid = secrets.token_hex(16)
        pid = model.create_payment(
            conn,
            order_id,
            body.payment_method,
            row["total_amount"],
            ref,
            rid if body.payment_method == "MOMO" else None,
        )
    try:
        url = order_service.payment_url(conn, order_id, pid, ref, body.payment_method, row["total_amount"])
    except Exception as exc:
        raise AppError(502, "PAYMENT_PROVIDER_ERROR", str(exc)) from exc
    return {"paymentUrl": url, "merchantTransactionRef": ref}


@orders.get("/{order_id}/tracking", response_model=OrderTrackingResponse, response_model_by_alias=True)
def tracking(
    order_id: int, user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)
):
    row = model.get_order(conn, order_id, user.user_id)
    if not row:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy đơn hàng")
    return {"order": row, "shipment": row["shipment"]}


@admin.get("", response_model=OrderPage, response_model_by_alias=True)
def admin_list(
    status: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    data, total = model.list_orders(conn, None, page, limit, status)
    return {"items": data, "meta": {"page": page, "limit": limit, "total": total}}


@admin.get("/{order_id}", response_model=OrderOut, response_model_by_alias=True)
def admin_detail(
    order_id: int, user: CurrentUser = Depends(require_role("STAFF", "ADMIN")), conn: Connection = Depends(get_conn)
):
    row = model.get_order(conn, order_id)
    if not row:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy đơn hàng")
    return row


@admin.patch("/{order_id}/status", response_model=OrderOut, response_model_by_alias=True)
def admin_update_status(
    order_id: int,
    body: OrderStatusUpdate,
    user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        row = model.get_order(conn, order_id, lock=True)
        if not row:
            raise AppError(404, "NOT_FOUND", "Không tìm thấy đơn hàng")
        old = row["order_status"]
        new = body.status
        allowed = {
            "CONFIRMED": {"SHIPPING"},
            "SHIPPING": {"DELIVERED"},
            "DELIVERED": set(),
            "CANCELLED": set(),
            "PENDING": set(),
        }
        if old == "PENDING" and new == "CANCELLED" and user.role == "ADMIN":
            order_service.cancel_pending(conn, order_id, "ADMIN_CANCELLED")
            return model.get_order(conn, order_id)
        if new not in allowed.get(old, set()):
            raise AppError(409, "INVALID_ORDER_TRANSITION", f"Không thể chuyển đơn từ {old} sang {new}")
        if new == "SHIPPING":
            carrier = (body.carrier or "").strip()
            tracking_number = (body.tracking_number or "").strip()
            if not carrier or not tracking_number:
                raise AppError(
                    400,
                    "SHIPPING_INFO_REQUIRED",
                    "Khi chuyển sang SHIPPING phải cung cấp carrier và tracking_number",
                )
            model.update_shipping(conn, order_id, carrier, tracking_number, "SHIPPED")
        elif new == "DELIVERED":
            model.update_shipping(conn, order_id, body.carrier, body.tracking_number, "DELIVERED")
        model.mark_order_status(conn, order_id, new)
    return model.get_order(conn, order_id)


@admin.patch("/{order_id}/shipment", response_model=ShipmentOut)
def admin_update_shipment(
    order_id: int,
    body: ShipmentUpdate,
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    changes = body.model_dump(exclude_unset=True)
    if body.estimated_delivery is not None and body.estimated_delivery.tzinfo is not None:
        changes["estimated_delivery"] = body.estimated_delivery.astimezone(UTC).replace(tzinfo=None)
    if body.delivery_status is None:
        changes.pop("delivery_status", None)

    with transaction(conn):
        order = model.get_order(conn, order_id, lock=True)
        if not order or not order["shipment"]:
            raise AppError(404, "NOT_FOUND", "Không tìm thấy vận đơn")
        status = order["order_status"]
        requested = body.delivery_status
        if status not in {"SHIPPING", "DELIVERED"} or (status == "DELIVERED" and requested not in {None, "DELIVERED"}):
            raise AppError(409, "INVALID_ORDER_TRANSITION", "Trạng thái đơn không cho phép cập nhật vận đơn này")
        model.patch_shipment(conn, order_id, changes)
        if status == "SHIPPING" and requested == "DELIVERED":
            model.mark_order_status(conn, order_id, "DELIVERED")
        return model.get_shipment(conn, order_id, lock=True)


router.include_router(orders)
router.include_router(admin)
