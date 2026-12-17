from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.db import to_vnd
from app.errors import AppError
from app.main import create_app
from app.schemas.base import CamelModel


class EchoIn(CamelModel):
    user_id: int
    full_name: str


def make_client() -> TestClient:
    app = create_app()
    router = APIRouter()

    @router.get("/boom")
    def boom():
        raise AppError(409, "OUT_OF_STOCK", "Sản phẩm đã hết hàng", {"variantId": 5})

    @router.post("/echo", response_model=EchoIn)
    def echo(body: EchoIn):
        return body

    app.include_router(router, prefix="/api/v1/test")
    return TestClient(app)


client = make_client()


def test_app_error_uses_shared_format():
    res = client.get("/api/v1/test/boom")
    assert res.status_code == 409
    assert res.json() == {
        "error": {"code": "OUT_OF_STOCK", "message": "Sản phẩm đã hết hàng", "details": {"variantId": 5}}
    }


def test_validation_error_returns_400():
    res = client.post("/api/v1/test/echo", json={"userId": "abc"})
    assert res.status_code == 400
    body = res.json()["error"]
    assert body["code"] == "VALIDATION_ERROR"
    assert set(body["details"]) == {"userId", "fullName"}
    assert body["details"]["fullName"] == "Bắt buộc"


def test_json_is_camel_case():
    res = client.post("/api/v1/test/echo", json={"userId": 7, "fullName": "An"})
    assert res.status_code == 200
    assert res.json() == {"userId": 7, "fullName": "An"}


def test_to_vnd_rounds_decimal():
    from decimal import Decimal

    assert to_vnd(Decimal("199999.50")) == 200000
    assert to_vnd(None) == 0
