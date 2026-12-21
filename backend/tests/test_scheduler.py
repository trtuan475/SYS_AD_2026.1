from app.scheduler import Job, run_job_once


def test_job_error_does_not_raise(monkeypatch):
    calls = []

    class FakeConn:
        def close(self):
            calls.append("closed")

    monkeypatch.setattr("app.scheduler.connect", lambda: FakeConn())

    def broken(_conn):
        calls.append("ran")
        raise ValueError("lỗi trong job")

    run_job_once(Job("broken", 60, broken))
    assert calls == ["ran", "closed"]


def test_expire_pending_orders_is_registered():
    from app.jobs import JOBS

    job = next(job for job in JOBS if job.name == "expire_pending_orders")
    assert job.interval_seconds == 60
    assert job.func.__name__ == "expire_pending_orders"
