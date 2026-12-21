from typing import Literal

from pymysql.connections import Connection

from app.models import activity_model

ActivityType = Literal["VIEW", "ADD_TO_CART", "PURCHASE"]


def record_activity(
    conn: Connection, user_id: int | None, visitor_id: str | None, product_id: int, activity_type: ActivityType
) -> None:
    """C4. Caller quản lý transaction và xử lý lỗi theo module-contracts.md."""
    if user_id is None and not visitor_id:
        return
    activity_model.insert(conn, user_id, visitor_id if user_id is None else None, product_id, activity_type)
