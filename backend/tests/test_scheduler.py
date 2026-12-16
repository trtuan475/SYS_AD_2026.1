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
