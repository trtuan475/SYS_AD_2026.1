"""Danh sách job định kỳ. Thêm job mới ở đây (xem app/scheduler.py).

Nguyễn Thế Châu (CP2): thêm job huỷ đơn PENDING quá hạn 15 phút, ví dụ
    Job("expire_pending_orders", 60, order_service.expire_pending_orders)
"""

from app.scheduler import Job

JOBS: list[Job] = []
