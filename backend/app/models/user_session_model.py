"""M_UserSession: câu SQL của bảng `user_session` (migration 001).

`session_id` là SHA-256 (hex) của token trong cookie `sid`, không phải token gốc.
Thời gian so sánh bằng NOW() của MySQL (kết nối đặt time_zone UTC), không dùng giờ máy chạy Python.
"""

from pymysql.connections import Connection


def create(conn: Connection, session_id: str, user_id: int, idle_minutes: int) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO user_session (session_id, user_id, expiry_time) VALUES (%s, %s, NOW() + INTERVAL %s MINUTE)",
            (session_id, user_id, idle_minutes),
        )


def find_with_user(conn: Connection, session_id: str) -> dict | None:
    """Session kèm thông tin user. `expired` = 1 khi đã quá expiry_time; `minutes_left` để quyết định gia hạn."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT s.session_id, s.status, s.user_id, u.username, u.role, u.status AS user_status, "
            "s.expiry_time <= NOW() AS expired, "
            "TIMESTAMPDIFF(SECOND, NOW(), s.expiry_time) / 60 AS minutes_left "
            "FROM user_session s JOIN user u ON u.user_id = s.user_id "
            "WHERE s.session_id = %s",
            (session_id,),
        )
        return cur.fetchone()


def extend(conn: Connection, session_id: str, idle_minutes: int) -> None:
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE user_session SET expiry_time = NOW() + INTERVAL %s MINUTE "
            "WHERE session_id = %s AND status = 'ACTIVE'",
            (idle_minutes, session_id),
        )


def set_status(conn: Connection, session_id: str, status: str) -> None:
    """Đổi session đang ACTIVE sang EXPIRED hoặc INVALIDATED."""
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE user_session SET status = %s WHERE session_id = %s AND status = 'ACTIVE'",
            (status, session_id),
        )


def invalidate_all_for_user(conn: Connection, user_id: int) -> None:
    """Dùng khi khoá tài khoản: huỷ mọi session đang ACTIVE của user."""
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE user_session SET status = 'INVALIDATED' WHERE user_id = %s AND status = 'ACTIVE'",
            (user_id,),
        )
