"""Job chạy định kỳ trong tiến trình backend (ví dụ huỷ đơn PENDING quá hạn, docs/payment-sequence.md).

Đăng ký job ở `app/jobs.py`:

    JOBS = [Job("expire_pending_orders", 60, order_service.expire_pending_orders)]

Mỗi lần chạy, job nhận một connection mới (`func(conn)`) và tự mở transaction nếu cần.
Job phải chạy lặp lại được an toàn (idempotent) và khoá dòng bằng `SELECT ... FOR UPDATE SKIP LOCKED`,
vì khi deploy nhiều worker uvicorn thì mỗi worker chạy một bản scheduler.
"""

import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass

from pymysql.connections import Connection

from app.db import connect

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Job:
    name: str
    interval_seconds: int
    func: Callable[[Connection], object]


def run_job_once(job: Job) -> None:
    """Chạy job một lần với connection riêng. Lỗi chỉ ghi log, không làm dừng scheduler."""
    try:
        conn = connect()
    except Exception:
        logger.exception("Job %s: không kết nối được DB", job.name)
        return
    try:
        job.func(conn)
    except Exception:
        logger.exception("Job %s lỗi", job.name)
    finally:
        conn.close()


class Scheduler:
    def __init__(self, jobs: list[Job]) -> None:
        self._jobs = jobs
        self._stop = threading.Event()
        self._threads: list[threading.Thread] = []

    def _loop(self, job: Job) -> None:
        while not self._stop.wait(job.interval_seconds):
            run_job_once(job)

    def start(self) -> None:
        for job in self._jobs:
            thread = threading.Thread(target=self._loop, args=(job,), name=f"job-{job.name}", daemon=True)
            thread.start()
            self._threads.append(thread)
        if self._jobs:
            logger.info("Scheduler started: %s", ", ".join(j.name for j in self._jobs))

    def stop(self) -> None:
        self._stop.set()
        for thread in self._threads:
            thread.join(timeout=5)
