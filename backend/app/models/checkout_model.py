from datetime import UTC, datetime

from pymysql.connections import Connection

from app.db import to_vnd


def _attach_utc(value):
    """DB DATETIME được lưu theo UTC nhưng không mang tzinfo."""
    if isinstance(value, datetime) and value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


def get_or_create_cart(conn: Connection, user_id: int) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO shopping_cart(user_id) VALUES(%s) ON DUPLICATE KEY UPDATE cart_id=LAST_INSERT_ID(cart_id)",
            (user_id,),
        )
        return int(cur.lastrowid)


def cart_detail(conn: Connection, user_id: int, lock: bool = False) -> dict:
    cart_id = get_or_create_cart(conn, user_id)
    suffix = " FOR UPDATE" if lock else ""
    with conn.cursor() as cur:
        cur.execute("SELECT cart_id FROM shopping_cart WHERE cart_id=%s" + suffix, (cart_id,))
        cur.fetchone()
        cur.execute(
            "SELECT ci.cart_item_id,"
            "ci.variant_id,ci.quantity,ci.unit_price,pv.product_id,"
            "p.name AS product_name,pv.size,pv.color, i.quantity-i.reserved_quantity"
            " AS available_quantity FROM cart_item ci JOIN product_variant pv"
            " ON pv.variant_id=ci.variant_id JOIN product p ON p.product_id=pv.product_id LEFT JOIN inventory i"
            " ON i.variant_id=pv.variant_id WHERE ci.cart_id=%s ORDER BY ci.cart_item_id",
            (cart_id,),
        )
        rows = cur.fetchall()
        items = []
        subtotal = 0
        for r in rows:
            price = to_vnd(r["unit_price"])
            line = price * int(r["quantity"])
            subtotal += line
            items.append(
                {
                    "cart_item_id": r["cart_item_id"],
                    "variant_id": r["variant_id"],
                    "product_id": r["product_id"],
                    "product_name": r["product_name"],
                    "size": r["size"],
                    "color": r["color"],
                    "quantity": int(r["quantity"]),
                    "unit_price": price,
                    "line_total": line,
                    "available_quantity": int(r["available_quantity"] or 0),
                }
            )
        cur.execute("UPDATE shopping_cart SET subtotal=%s WHERE cart_id=%s", (subtotal, cart_id))
    return {"cart_id": cart_id, "items": items, "subtotal": subtotal}


def variant_for_cart(conn: Connection, variant_id: int, lock: bool = False) -> dict | None:
    sql = (
        "SELECT pv.variant_id,pv.price,pv.size,pv.color,p.product_id,p.name"
        " AS product_name,p.status,i.quantity-i.reserved_quantity AS available_quantity FROM product_variant pv "
        "JOIN product p ON p.product_id=pv.product_id LEFT JOIN inventory i ON i.variant_id=pv.variant_id"
        " WHERE pv.variant_id=%s"
    )
    if lock:
        sql += " FOR UPDATE"
    with conn.cursor() as cur:
        cur.execute(sql, (variant_id,))
        return cur.fetchone()


def add_cart_item(conn: Connection, user_id: int, variant_id: int, quantity: int) -> int:
    cart_id = get_or_create_cart(conn, user_id)
    v = variant_for_cart(conn, variant_id, True)
    if not v or v["status"] != "ACTIVE":
        raise ValueError("VARIANT_NOT_AVAILABLE")
    with conn.cursor() as cur:
        cur.execute(
            "SELECT quantity FROM cart_item WHERE cart_id=%s AND variant_id=%s FOR UPDATE", (cart_id, variant_id)
        )
        old = cur.fetchone()
        new_qty = quantity + (int(old["quantity"]) if old else 0)
        if new_qty > int(v["available_quantity"] or 0):
            raise ValueError("OUT_OF_STOCK")
        if old:
            cur.execute(
                "UPDATE cart_item SET quantity=%s,unit_price=%s WHERE cart_id=%s AND variant_id=%s",
                (new_qty, v["price"], cart_id, variant_id),
            )
        else:
            cur.execute(
                "INSERT INTO cart_item(cart_id,variant_id,quantity,unit_price) VALUES(%s,%s,%s,%s)",
                (cart_id, variant_id, quantity, v["price"]),
            )
    return int(v["product_id"])


def update_cart_item(conn: Connection, user_id: int, item_id: int, quantity: int) -> None:
    cart_id = get_or_create_cart(conn, user_id)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT variant_id FROM cart_item WHERE cart_item_id=%s AND cart_id=%s FOR UPDATE", (item_id, cart_id)
        )
        row = cur.fetchone()
        if not row:
            raise LookupError("CART_ITEM_NOT_FOUND")
        if quantity == 0:
            cur.execute("DELETE FROM cart_item WHERE cart_item_id=%s", (item_id,))
            return
    v = variant_for_cart(conn, int(row["variant_id"]), True)
    if not v or quantity > int(v["available_quantity"] or 0):
        raise ValueError("OUT_OF_STOCK")
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE cart_item SET quantity=%s,unit_price=%s WHERE cart_item_id=%s", (quantity, v["price"], item_id)
        )


def clear_cart(conn: Connection, user_id: int) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "DELETE ci FROM cart_item ci JOIN shopping_cart c ON c.cart_id=ci.cart_id WHERE c.user_id=%s", (user_id,)
        )


def clear_purchased_items(conn: Connection, user_id: int, purchased_items: list[dict]) -> None:
    """Remove only quantities included in the paid order; preserve later cart additions."""
    cart_id = get_or_create_cart(conn, user_id)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT variant_id,quantity FROM cart_item WHERE cart_id=%s FOR UPDATE",
            (cart_id,),
        )
        quantities = {int(row["variant_id"]): int(row["quantity"]) for row in cur.fetchall()}
        for item in purchased_items:
            variant_id = int(item["variant_id"])
            purchased_quantity = int(item["quantity"])
            current_quantity = quantities.get(variant_id)
            if current_quantity is None:
                continue
            remaining = current_quantity - purchased_quantity
            if remaining <= 0:
                cur.execute(
                    "DELETE FROM cart_item WHERE cart_id=%s AND variant_id=%s",
                    (cart_id, variant_id),
                )
            else:
                cur.execute(
                    "UPDATE cart_item SET quantity=%s WHERE cart_id=%s AND variant_id=%s",
                    (remaining, cart_id, variant_id),
                )


def record_purchase_activity(conn: Connection, user_id: int, order_id: int) -> None:
    """Record one PURCHASE activity per purchased product (C4)."""
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO customer_activity (user_id, visitor_id, product_id, activity_type)
            SELECT %s, NULL, pv.product_id, 'PURCHASE'
            FROM order_item oi
            JOIN product_variant pv ON pv.variant_id = oi.variant_id
            WHERE oi.order_id = %s
            """,
            (user_id, order_id),
        )


def get_cart_rows_for_checkout(conn: Connection, user_id: int, lock: bool = False) -> list[dict]:
    cart_id = get_or_create_cart(conn, user_id)
    suffix = " FOR UPDATE" if lock else ""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT ci.variant_id,pv.product_id,ci.quantity,pv.price AS unit_price,"
            "p.name AS product_name,pv.size,pv.color "
            "FROM cart_item ci JOIN product_variant pv ON pv.variant_id=ci.variant_id JOIN product p ON"
            " p.product_id=pv.product_id WHERE ci.cart_id=%s ORDER BY ci.variant_id" + suffix,
            (cart_id,),
        )
        return list(cur.fetchall())


def create_order_rows(
    conn: Connection,
    user_id: int,
    data: dict,
    promotion_id: int | None,
    subtotal: int,
    discount: int,
    shipping: int,
    total: int,
    expires_at: datetime,
    cart_items: list[dict] | None = None,
) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO orders(user_id,promotion_id,recipient_name,"
            "shipping_address,contact_phone,delivery_note,subtotal,"
            "discount_amount,shipping_fee,total_amount,order_status,expires_at)"
            " VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'PENDING',%s)",
            (
                user_id,
                promotion_id,
                data["recipient_name"],
                data["shipping_address"],
                data["contact_phone"],
                data.get("delivery_note"),
                subtotal,
                discount,
                shipping,
                total,
                expires_at,
            ),
        )
        order_id = int(cur.lastrowid)
        rows = cart_items if cart_items is not None else get_cart_rows_for_checkout(conn, user_id)
        for r in rows:
            cur.execute(
                "INSERT INTO order_item(order_id,variant_id,quantity,unit_price) VALUES(%s,%s,%s,%s)",
                (order_id, r["variant_id"], r["quantity"], r["unit_price"]),
            )
        return order_id


def create_payment(
    conn: Connection, order_id: int, gateway: str, amount: int, merchant_ref: str, request_id: str | None = None
) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO payment(order_id,gateway,amount,merchant_transaction_ref,provider_request_id)"
            " VALUES(%s,%s,%s,%s,%s)",
            (order_id, gateway, amount, merchant_ref, request_id),
        )
        return int(cur.lastrowid)


def get_order(conn: Connection, order_id: int, user_id: int | None = None, *, lock: bool = False) -> dict | None:
    sql = "SELECT * FROM orders WHERE order_id=%s"
    params = [order_id]
    if user_id is not None:
        sql += " AND user_id=%s"
        params.append(user_id)
    if lock:
        sql += " FOR UPDATE"
    with conn.cursor() as cur:
        cur.execute(sql, tuple(params))
        o = cur.fetchone()
        if not o:
            return None
        for k in ("subtotal", "discount_amount", "shipping_fee", "total_amount"):
            o[k] = to_vnd(o[k])
        for k in ("expires_at", "created_at", "updated_at"):
            o[k] = _attach_utc(o.get(k))
        cur.execute(
            "SELECT oi.order_item_id,oi.variant_id,oi.quantity,oi.unit_price,"
            "p.name AS product_name,pv.size,pv.color "
            "FROM order_item oi JOIN product_variant pv ON pv.variant_id=oi.variant_id JOIN product p "
            "ON p.product_id=pv.product_id WHERE oi.order_id=%s",
            (order_id,),
        )
        o["items"] = [
            {
                "order_item_id": r["order_item_id"],
                "variant_id": r["variant_id"],
                "product_name": r["product_name"],
                "size": r["size"],
                "color": r["color"],
                "quantity": r["quantity"],
                "unit_price": to_vnd(r["unit_price"]),
                "line_total": to_vnd(r["unit_price"]) * r["quantity"],
            }
            for r in cur.fetchall()
        ]
        cur.execute(
            "SELECT payment_id,gateway,amount,payment_status,merchant_transaction_ref,"
            "provider_transaction_ref,created_at,paid_at FROM payment WHERE"
            " order_id=%s ORDER BY payment_id DESC",
            (order_id,),
        )
        o["payments"] = [
            {
                **r,
                "amount": to_vnd(r["amount"]),
                "created_at": _attach_utc(r["created_at"]),
                "paid_at": _attach_utc(r["paid_at"]),
            }
            for r in cur.fetchall()
        ]
        o["payment_status"] = o["payments"][0]["payment_status"] if o["payments"] else "PENDING"
    o["shipment"] = get_shipment(conn, order_id, lock=lock)
    return o


def get_shipment(conn: Connection, order_id: int, *, lock: bool = False) -> dict | None:
    sql = (
        "SELECT shipment_id,carrier,tracking_number,delivery_status,estimated_delivery,shipped_at,delivered_at "
        "FROM shipment WHERE order_id=%s"
    )
    with conn.cursor() as cur:
        cur.execute(sql + (" FOR UPDATE" if lock else ""), (order_id,))
        shipment = cur.fetchone()
    if shipment:
        for key in ("estimated_delivery", "shipped_at", "delivered_at"):
            shipment[key] = _attach_utc(shipment[key])
    return shipment


def patch_shipment(conn: Connection, order_id: int, changes: dict) -> None:
    columns = ("carrier", "tracking_number", "estimated_delivery", "delivery_status")
    assignments = [f"{column}=%s" for column in columns if column in changes]
    if not assignments:
        return
    status = changes.get("delivery_status")
    if status in {"SHIPPED", "IN_TRANSIT", "DELIVERED"}:
        assignments.append("shipped_at=COALESCE(shipped_at,UTC_TIMESTAMP())")
    if status == "DELIVERED":
        assignments.append("delivered_at=COALESCE(delivered_at,UTC_TIMESTAMP())")
    with conn.cursor() as cur:
        cur.execute(
            f"UPDATE shipment SET {','.join(assignments)} WHERE order_id=%s",
            (*[changes[column] for column in columns if column in changes], order_id),
        )


def list_orders(
    conn: Connection, user_id: int | None, page: int, limit: int, status: str | None = None
) -> tuple[list[dict], int]:
    where = []
    params = []
    if user_id is not None:
        where.append("user_id=%s")
        params.append(user_id)
    if status:
        where.append("order_status=%s")
        params.append(status)
    clause = " WHERE " + " AND ".join(where) if where else ""
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) total FROM orders" + clause, tuple(params))
        total = int(cur.fetchone()["total"])
        cur.execute(
            "SELECT order_id FROM orders" + clause + " ORDER BY created_at DESC LIMIT %s OFFSET %s",
            tuple([*params, limit, (page - 1) * limit]),
        )
        ids = [r["order_id"] for r in cur.fetchall()]
    return [get_order(conn, int(i), user_id) for i in ids], total


def update_payment_result(
    conn: Connection, payment_id: int, status: str, code: str, message: str, provider_ref: str | None
) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE payment SET payment_status=%s,provider_response_code=%s,provider_message=%s,"
            "provider_transaction_ref=COALESCE(%s,provider_transaction_ref),"
            "paid_at=IF(%s='SUCCESS',UTC_TIMESTAMP(),paid_at)"
            " WHERE payment_id=%s",
            (status, code, message, provider_ref, status, payment_id),
        )


def payment_by_ref(conn: Connection, merchant_ref: str, lock: bool = False) -> dict | None:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.*,o.order_status,o.expires_at,o.user_id FROM payment p JOIN orders o ON o.order_id=p.order_id"
            " WHERE p.merchant_transaction_ref=%s" + (" FOR UPDATE" if lock else ""),
            (merchant_ref,),
        )
        return cur.fetchone()


def order_items_stock(conn: Connection, order_id: int) -> list[dict]:
    with conn.cursor() as cur:
        cur.execute("SELECT variant_id,quantity FROM order_item WHERE order_id=%s ORDER BY variant_id", (order_id,))
        return list(cur.fetchall())


def mark_order_status(conn: Connection, order_id: int, status: str) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE orders SET order_status=%s,cancelled_at=IF(%s='CANCELLED',UTC_TIMESTAMP(),cancelled_at)"
            " WHERE order_id=%s",
            (status, status, order_id),
        )


def update_shipping(conn: Connection, order_id: int, carrier: str | None, tracking: str | None, status: str) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO shipment(order_id,carrier,tracking_number,delivery_status,shipped_at,delivered_at)"
            " VALUES(%s,%s,%s,%s,IF(%s IN ('SHIPPED','IN_TRANSIT','DELIVERED'),UTC_TIMESTAMP(),NULL),"
            "IF(%s='DELIVERED',UTC_TIMESTAMP(),NULL)) "
            "ON DUPLICATE KEY UPDATE carrier=COALESCE(VALUES(carrier),carrier),"
            "tracking_number=COALESCE(VALUES(tracking_number),tracking_number),"
            "delivery_status=VALUES(delivery_status),"
            "shipped_at=IF(VALUES(delivery_status) IN ('SHIPPED','IN_TRANSIT','DELIVERED'),"
            "COALESCE(shipped_at,UTC_TIMESTAMP()),shipped_at),delivered_at=IF(VALUES(delivery_status)='DELIVERED',"
            "UTC_TIMESTAMP(),delivered_at)",
            (order_id, carrier, tracking, status, status, status),
        )


def has_delivered_purchase(conn: Connection, user_id: int, product_id: int) -> bool:
    """Kiểm tra khách hàng đã nhận sản phẩm thành công."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT 1
            FROM orders o
            JOIN order_item oi ON oi.order_id = o.order_id
            JOIN product_variant pv ON pv.variant_id = oi.variant_id
            WHERE o.user_id = %s
            AND o.order_status = 'DELIVERED'
            AND pv.product_id = %s
            LIMIT 1
            """,
            (user_id, product_id),
        )
        return cur.fetchone() is not None
