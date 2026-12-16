def test_health_returns_ok(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_unknown_route_returns_shared_error_format(client):
    res = client.get("/api/v1/does-not-exist")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "NOT_FOUND"


def test_missing_upload_returns_shared_error_format(client):
    res = client.get("/uploads/products/khong-co.webp")
    assert res.status_code == 404
    assert res.json()["error"]["code"] == "NOT_FOUND"
