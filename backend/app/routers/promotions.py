"""Khuyến mãi (A4): /promotions/validate, /admin/promotions. Phụ trách: Lê Hoàng Việt."""

from fastapi import APIRouter, Depends, Query, status
from pymysql.connections import Connection

from app.db import get_conn, transaction
from app.dependencies.auth import CurrentUser, require_role
from app.schemas.promotions import (
    PromotionInput,
    PromotionListResponse,
    PromotionResponse,
    PromotionState,
    PromotionStatusRequest,
    PromotionValidationOut,
    ValidatePromotionRequest,
)
from app.services import promotion_service

router = APIRouter(tags=["Promotions"])


@router.post("/promotions/validate", response_model=PromotionValidationOut)
def validate_promotion_code(
    body: ValidatePromotionRequest,
    user: CurrentUser = Depends(require_role("CUSTOMER")),
    conn: Connection = Depends(get_conn),
):
    """Xem trước số tiền giảm cho giỏ của chính khách; server tự lấy giỏ, không nhận số tiền từ client."""
    return promotion_service.validate_promotion_for_cart(conn, user.user_id, body.code)


@router.get("/admin/promotions", response_model=PromotionListResponse)
def get_promotions(
    state: PromotionState | None = None,
    q: str | None = Query(default=None, max_length=100),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    _user: CurrentUser = Depends(require_role("ADMIN")),
    conn: Connection = Depends(get_conn),
):
    return promotion_service.list_promotions(conn, state, q, page, limit)


@router.get("/admin/promotions/{promotion_id}", response_model=PromotionResponse)
def get_promotion(
    promotion_id: int,
    _user: CurrentUser = Depends(require_role("ADMIN")),
    conn: Connection = Depends(get_conn),
):
    return {"promotion": promotion_service.get_promotion(conn, promotion_id)}


@router.post("/admin/promotions", status_code=status.HTTP_201_CREATED, response_model=PromotionResponse)
def create_promotion(
    body: PromotionInput,
    _user: CurrentUser = Depends(require_role("ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        return {"promotion": promotion_service.create_promotion(conn, body)}


@router.put("/admin/promotions/{promotion_id}", response_model=PromotionResponse)
def update_promotion(
    promotion_id: int,
    body: PromotionInput,
    _user: CurrentUser = Depends(require_role("ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        return {"promotion": promotion_service.update_promotion(conn, promotion_id, body)}


@router.patch("/admin/promotions/{promotion_id}/status", response_model=PromotionResponse)
def set_promotion_status(
    promotion_id: int,
    body: PromotionStatusRequest,
    _user: CurrentUser = Depends(require_role("ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        return {"promotion": promotion_service.set_promotion_active(conn, promotion_id, body.is_active)}
