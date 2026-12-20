"""Review (U9): /products/{id}/reviews, /reviews, /reviews/eligibility. Phụ trách: Lê Hoàng Việt."""

from fastapi import APIRouter, Depends, Query, status
from pymysql.connections import Connection

from app.db import get_conn, transaction
from app.dependencies.auth import CurrentUser, require_role
from app.schemas.reviews import ReviewEligibilityResponse, ReviewInput, ReviewListResponse, ReviewResponse
from app.services import review_service

router = APIRouter(tags=["Reviews"])


@router.get("/products/{product_id}/reviews", response_model=ReviewListResponse)
def list_product_reviews(
    product_id: int,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    conn: Connection = Depends(get_conn),
):
    """Công khai. Chỉ review APPROVED, mới nhất trước; không trả email hay user_id người viết."""
    return review_service.get_product_reviews(conn, product_id, page, limit)


@router.get("/reviews/eligibility", response_model=ReviewEligibilityResponse)
def get_review_eligibility(
    order_id: int = Query(alias="orderId", ge=1),
    user: CurrentUser = Depends(require_role("CUSTOMER")),
    conn: Connection = Depends(get_conn),
):
    """Mỗi sản phẩm của đơn có được đánh giá không. Đơn của người khác trả 404."""
    return review_service.check_review_eligibility(conn, user, order_id)


@router.post("/reviews", status_code=status.HTTP_201_CREATED, response_model=ReviewResponse)
def create_review(
    body: ReviewInput,
    user: CurrentUser = Depends(require_role("CUSTOMER")),
    conn: Connection = Depends(get_conn),
):
    """Gửi đánh giá: có đơn DELIVERED chứa sản phẩm, mỗi sản phẩm một lần; lưu APPROVED."""
    with transaction(conn):
        review = review_service.submit_review(conn, user, body)
    return {"review": review}
