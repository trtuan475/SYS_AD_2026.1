"""Danh sách job định kỳ. Thêm job mới ở đây (xem app/scheduler.py).

Nguyễn Thế Châu (CP2): thêm job huỷ đơn PENDING quá hạn 15 phút, ví dụ
    Job("expire_pending_orders", 60, order_service.expire_pending_orders)
"""

from app.scheduler import Job
from app.services.order_service import expire_pending_orders

# Kiểm tra mỗi phút; service chỉ huỷ đơn PENDING đã quá expires_at.
JOBS: list[Job] = [Job("expire_pending_orders", 60, expire_pending_orders)]
