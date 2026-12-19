from datetime import UTC, datetime

from pymysql.connections import Connection


def _format_row(row: dict) -> dict:
    updated_at = row["updated_at"]
    if isinstance(updated_at, datetime) and updated_at.tzinfo is None:
        updated_at = updated_at.replace(tzinfo=UTC)
    qty = int(row["quantity"])
    reserved = int(row["reserved_quantity"])
    return {
        "inventory_id": row["inventory_id"],
        "variant_id": row["variant_id"],
        "product_id": row["product_id"],
        "product_name": row["product_name"],
        "size": row["size"],
        "color": row["color"],
        "quantity": qty,
        "reserved_quantity": reserved,
        "available_quantity": qty - reserved,
        "updated_at": updated_at,
    }


def list_inventory(
    conn: Connection, *, low_stock_only: bool = False, threshold: int = 5, page: int = 1, limit: int = 20
) -> tuple[list[dict], int]:
    where = "(i.quantity - i.reserved_quantity) <= %s" if low_stock_only else "1 = 1"
    params: list[object] = [threshold] if low_stock_only else []

    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) AS total FROM inventory i WHERE {where}", tuple(params))
        total = int(cur.fetchone()["total"])

        offset = (page - 1) * limit
        cur.execute(
            f"SELECT i.inventory_id, i.variant_id, pv.product_id, p.name AS product_name, "
            f"pv.size, pv.color, i.quantity, i.reserved_quantity, i.updated_at "
            f"FROM inventory i "
            f"JOIN product_variant pv ON pv.variant_id = i.variant_id "
            f"JOIN product p ON p.product_id = pv.product_id "
            f"WHERE {where} "
            f"ORDER BY i.variant_id ASC LIMIT %s OFFSET %s",
            tuple([*params, limit, offset]),
        )
        rows = cur.fetchall()
    return [_format_row(r) for r in rows], total


def find_by_variant_id(conn: Connection, variant_id: int, for_update: bool = False) -> dict | None:
    lock = " FOR UPDATE" if for_update else ""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT i.inventory_id, i.variant_id, pv.product_id, p.name AS product_name, "
            "pv.size, pv.color, i.quantity, i.reserved_quantity, i.updated_at "
            "FROM inventory i "
            "JOIN product_variant pv ON pv.variant_id = i.variant_id "
            "JOIN product p ON p.product_id = pv.product_id "
            f"WHERE i.variant_id = %s{lock}",
            (variant_id,),
        )
        row = cur.fetchone()
    return _format_row(row) if row else None


def update_quantity(conn: Connection, variant_id: int, quantity: int) -> None:
    with conn.cursor() as cur:
        cur.execute("UPDATE inventory SET quantity = %s WHERE variant_id = %s", (quantity, variant_id))


def adjust_reserved(conn: Connection, variant_id: int, delta_reserved: int) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE inventory SET reserved_quantity = reserved_quantity + %s WHERE variant_id = %s",
            (delta_reserved, variant_id),
        )


def commit_deduction(conn: Connection, variant_id: int, qty: int) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE inventory SET quantity = quantity - %s, reserved_quantity = reserved_quantity - %s "
            "WHERE variant_id = %s",
            (qty, qty, variant_id),
        )
