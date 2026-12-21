from pymysql.connections import Connection


def list_candidates(
    conn: Connection,
    user_id: int | None,
    visitor_id: str | None,
    limit: int,
    exclude_product_id: int | None,
    *,
    personalized: bool,
) -> list[dict]:
    if user_id is not None:
        identity = "a.user_id = %s"
        identity_value = user_id
    else:
        identity = "a.visitor_id = %s AND a.user_id IS NULL"
        identity_value = visitor_id

    with conn.cursor() as cur:
        cur.execute(
            f"""
            WITH category_scores AS (
                SELECT viewed.category_id,
                       SUM(CASE a.activity_type WHEN 'VIEW' THEN 1 WHEN 'ADD_TO_CART' THEN 3 ELSE 5 END) AS score
                FROM customer_activity a
                JOIN product viewed ON viewed.product_id = a.product_id
                WHERE {identity} AND a.created_at >= UTC_TIMESTAMP() - INTERVAL 90 DAY
                GROUP BY viewed.category_id
            ),
            popularity AS (
                SELECT product_id, COUNT(*) AS purchases
                FROM customer_activity
                WHERE activity_type = 'PURCHASE' AND created_at >= UTC_TIMESTAMP() - INTERVAL 30 DAY
                GROUP BY product_id
            )
            SELECT p.product_id, p.category_id, c.name AS category_name, p.name, p.base_price, p.images, p.status,
                   1 AS in_stock
            FROM product p
            JOIN category c ON c.category_id = p.category_id
            LEFT JOIN category_scores s ON s.category_id = p.category_id
            LEFT JOIN popularity pop ON pop.product_id = p.product_id
            WHERE p.status = 'ACTIVE'
                AND (%s IS NULL OR p.product_id <> %s)
                AND (NOT %s OR s.score IS NOT NULL)
                AND EXISTS (
                    SELECT 1 FROM product_variant pv
                    JOIN inventory i ON i.variant_id = pv.variant_id
                    WHERE pv.product_id = p.product_id AND i.quantity > i.reserved_quantity
                )
                AND NOT EXISTS (
                    SELECT 1 FROM customer_activity a
                    WHERE {identity} AND a.product_id = p.product_id AND a.activity_type = 'PURCHASE'
                )
            ORDER BY CASE WHEN %s THEN COALESCE(s.score, 0) ELSE 0 END DESC,
                     COALESCE(pop.purchases, 0) DESC, p.product_id DESC
            LIMIT %s
            """,
            (identity_value, exclude_product_id, exclude_product_id, personalized, identity_value, personalized, limit),
        )
        return list(cur.fetchall())
