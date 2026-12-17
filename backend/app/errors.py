"""Format lỗi chung: { "error": { "code", "message", "details"? } } (docs/conventions.md)."""

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Lỗi nghiệp vụ có mã HTTP và mã lỗi cố định. Ném từ router hoặc service.

    Ví dụ: raise AppError(409, "OUT_OF_STOCK", "Sản phẩm đã hết hàng", {"variantId": 5})
    `headers`: header thêm vào response lỗi, ví dụ Set-Cookie để xoá cookie session hết hạn.
    """

    def __init__(
        self,
        status: int,
        code: str,
        message: str,
        details: Any = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.details = details
        self.headers = headers


def error_body(code: str, message: str, details: Any = None) -> dict:
    error: dict[str, Any] = {"code": code, "message": message}
    if details is not None:
        error["details"] = details
    return {"error": error}


def _validation_message(err: dict) -> str:
    if err["type"] == "missing":
        return "Bắt buộc"
    if err["type"] == "value_error":
        # Lỗi do validator tự viết: bỏ tiền tố "Value error, " của Pydantic
        return str(err["ctx"]["error"])
    return err["msg"]


_HTTP_CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHENTICATED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status,
            content=error_body(exc.code, exc.message, exc.details),
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    def handle_validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
        # Dữ liệu sai kiểu/thiếu trường: trả 400 (không dùng 422 mặc định của FastAPI).
        # details: { "<tên trường camelCase>": "<lỗi đầu tiên của trường>" } (openapi.yaml, ErrorResponse)
        details: dict[str, str] = {}
        for err in exc.errors():
            field = ".".join(str(p) for p in err["loc"][1:]) or "body"
            details.setdefault(field, _validation_message(err))
        return JSONResponse(status_code=400, content=error_body("VALIDATION_ERROR", "Dữ liệu không hợp lệ", details))

    @app.exception_handler(StarletteHTTPException)
    def handle_http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        if exc.status_code == 404:
            message = f"Route {request.method} {request.url.path} not found"
        else:
            message = str(exc.detail)
        code = _HTTP_CODES.get(exc.status_code, "HTTP_ERROR")
        return JSONResponse(status_code=exc.status_code, content=error_body(code, message))

    @app.exception_handler(Exception)
    def handle_unexpected(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error", exc_info=exc)
        return JSONResponse(status_code=500, content=error_body("INTERNAL_ERROR", "Internal server error"))
