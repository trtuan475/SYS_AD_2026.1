from pymysql.connections import Connection


def insert(conn: Connection, user_id: int | None, visitor_id: str | None, product_id: int, activity_type: str) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO customer_activity (user_id, visitor_id, product_id, activity_type) VALUES (%s, %s, %s, %s)",
            (user_id, visitor_id, product_id, activity_type),
        )
