from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.db import ping_db

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
def get_health() -> dict:
    return {"status": "ok", "service": "clothing-shop-backend"}


@router.get("/db")
def get_db_health():
    try:
        ping_db()
    except Exception as exc:  # báo DB down cho trang chủ, không làm sập API
        code = exc.args[0] if exc.args else type(exc).__name__
        return JSONResponse(status_code=503, content={"status": "error", "db": "down", "message": str(code)})
    return {"status": "ok", "db": "up"}
