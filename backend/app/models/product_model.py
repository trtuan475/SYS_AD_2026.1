import json
from datetime import UTC, datetime

from pymysql.connections import Connection

from app.db import to_vnd


def _parse_images(raw: str | list | None) -> list[str]:
    if not raw:
        return []
    if isinstance(raw, list):
        return raw
    return json.loads(raw)


def _format_dt(value: datetime | None) -> datetime | None:
    if isinstance(value, datetime) and value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


def list_categories(conn: Connection, active_only: bool = True) -> list[dict]:
    sql = "SELECT category_id, name, description, status FROM category"
    if active_only:
        sql += " WHERE status = 'ACTIVE'"
    sql += " ORDER BY category_id ASC"
    with conn.cursor() as cur:
        cur.execute(sql)
        return list(cur.fetchall())


def find_category_by_id(conn: Connection, category_id: int) -> dict | None:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT category_id, name, description, status FROM category WHERE category_id = %s",
            (category_id,),
        )
        return cur.fetchone()


def create_category(conn: Connection, name: str, description: str | None) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO category (name, description, status) VALUES (%s, %s, 'ACTIVE')",
            (name, description),
        )
        return cur.lastrowid


def search_products(
    conn: Connection,
    *,
    q: str | None = None,
    category_id: int | None = None,
    size: str | None = None,
    color: str | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    include_inactive: bool = False,
    page: int = 1,
    limit: int = 20,
) -> tuple[list[dict], int]:
    where: list[str] = []
    params: list[object] = []

    if not include_inactive:
        where.append("p.status = 'ACTIVE'")
    if q:
        where.append("MATCH(p.name, p.description) AGAINST(%s IN NATURAL LANGUAGE MODE)")
        params.append(q)
    if category_id is not None:
        where.append("p.category_id = %s")
        params.append(category_id)
    if min_price is not None:
        where.append("p.base_price >= %s")
        params.append(min_price)
    if max_price is not None:
        where.append("p.base_price <= %s")
        params.append(max_price)
    if size or color:
        sub_where = ["pv.product_id = p.product_id"]
        if size:
            sub_where.append("pv.size = %s")
            params.append(size)
        if color:
            sub_where.append("pv.color = %s")
            params.append(color)
        where.append(f"EXISTS (SELECT 1 FROM product_variant pv WHERE {' AND '.join(sub_where)})")

    where_sql = f"WHERE {' AND '.join(where)}" if where else ""

    select_extra = ""
    select_params: list[object] = []
    order_sql = "ORDER BY p.product_id DESC"
    if q:
        escaped_q = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        select_extra = (
            ", (p.name LIKE %s) AS name_match, "
            "MATCH(p.name, p.description) AGAINST(%s IN NATURAL LANGUAGE MODE) AS relevance "
        )
        select_params.extend([f"%{escaped_q}%", q])
        order_sql = "ORDER BY name_match DESC, relevance DESC, p.product_id DESC"

    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) AS total FROM product p {where_sql}", tuple(params))
        total = int(cur.fetchone()["total"])

        offset = (page - 1) * limit
        cur.execute(
            f"SELECT p.product_id, p.category_id, c.name AS category_name, p.name, p.base_price, "
            f"p.images, p.status, "
            f"EXISTS ("
            f"  SELECT 1 FROM product_variant pv "
            f"  JOIN inventory i ON i.variant_id = pv.variant_id "
            f"  WHERE pv.product_id = p.product_id AND (i.quantity - i.reserved_quantity) > 0"
            f") AS in_stock"
            f"{select_extra} "
            f"FROM product p "
            f"JOIN category c ON c.category_id = p.category_id "
            f"{where_sql} "
            f"{order_sql} "
            f"LIMIT %s OFFSET %s",
            tuple([*select_params, *params, limit, offset]),
        )
        rows = cur.fetchall()

    return [format_product_summary(row) for row in rows], total


def format_product_summary(r: dict) -> dict:
    return {
        "product_id": r["product_id"],
        "category_id": r["category_id"],
        "category_name": r["category_name"],
        "name": r["name"],
        "base_price": to_vnd(r["base_price"]),
        "images": _parse_images(r["images"]),
        "status": r["status"],
        "in_stock": bool(r["in_stock"]),
    }


def find_product_detail(conn: Connection, product_id: int, include_inactive: bool = False) -> dict | None:
    sql = (
        "SELECT p.product_id, p.category_id, c.name AS category_name, p.name, p.description, "
        "p.base_price, p.images, p.status, p.created_at "
        "FROM product p JOIN category c ON c.category_id = p.category_id "
        "WHERE p.product_id = %s"
    )
    if not include_inactive:
        sql += " AND p.status = 'ACTIVE'"
    with conn.cursor() as cur:
        cur.execute(sql, (product_id,))
        row = cur.fetchone()
        if row is None:
            return None

        cur.execute(
            "SELECT pv.variant_id, pv.product_id, pv.size, pv.color, pv.price, "
            "COALESCE(i.quantity, 0) AS quantity, COALESCE(i.reserved_quantity, 0) AS reserved_quantity "
            "FROM product_variant pv "
            "LEFT JOIN inventory i ON i.variant_id = pv.variant_id "
            "WHERE pv.product_id = %s ORDER BY pv.variant_id ASC",
            (product_id,),
        )
        variant_rows = cur.fetchall()

    variants = [
        {
            "variant_id": v["variant_id"],
            "product_id": v["product_id"],
            "size": v["size"],
            "color": v["color"],
            "price": to_vnd(v["price"]),
            "quantity": int(v["quantity"]),
            "reserved_quantity": int(v["reserved_quantity"]),
            "available_quantity": int(v["quantity"]) - int(v["reserved_quantity"]),
        }
        for v in variant_rows
    ]
    return {
        "product_id": row["product_id"],
        "category_id": row["category_id"],
        "category_name": row["category_name"],
        "name": row["name"],
        "description": row["description"],
        "base_price": to_vnd(row["base_price"]),
        "images": _parse_images(row["images"]),
        "status": row["status"],
        "in_stock": any(v["available_quantity"] > 0 for v in variants),
        "created_at": _format_dt(row["created_at"]),
        "variants": variants,
    }


def create_product(
    conn: Connection,
    *,
    category_id: int,
    name: str,
    description: str | None,
    base_price: int,
    images: list[str],
    status: str,
) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO product (category_id, name, description, base_price, images, status) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (category_id, name, description, base_price, json.dumps(images), status),
        )
        return cur.lastrowid


def update_product(
    conn: Connection,
    product_id: int,
    *,
    category_id: int,
    name: str,
    description: str | None,
    base_price: int,
    images: list[str],
    status: str,
) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE product SET category_id = %s, name = %s, description = %s, "
            "base_price = %s, images = %s, status = %s WHERE product_id = %s",
            (category_id, name, description, base_price, json.dumps(images), status, product_id),
        )


def create_variant_with_inventory(
    conn: Connection, *, product_id: int, size: str, color: str, price: int, initial_stock: int
) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO product_variant (product_id, size, color, price) VALUES (%s, %s, %s, %s)",
            (product_id, size, color, price),
        )
        variant_id = cur.lastrowid
        cur.execute(
            "INSERT INTO inventory (variant_id, quantity, reserved_quantity) VALUES (%s, %s, 0)",
            (variant_id, initial_stock),
        )
        return variant_id


def upsert_variant_with_inventory(
    conn: Connection, *, product_id: int, size: str, color: str, price: int, initial_stock: int
) -> int:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT variant_id FROM product_variant WHERE product_id = %s AND size = %s AND color = %s",
            (product_id, size, color),
        )
        existing = cur.fetchone()
        if existing:
            cur.execute("UPDATE product_variant SET price = %s WHERE variant_id = %s", (price, existing["variant_id"]))
            return existing["variant_id"]
    return create_variant_with_inventory(
        conn, product_id=product_id, size=size, color=color, price=price, initial_stock=initial_stock
    )


def deactivate_product(conn: Connection, product_id: int) -> bool:
    with conn.cursor() as cur:
        cur.execute("UPDATE product SET status = 'INACTIVE' WHERE product_id = %s", (product_id,))
        return cur.rowcount > 0
