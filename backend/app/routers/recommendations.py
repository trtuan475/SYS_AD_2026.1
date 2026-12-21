from fastapi import APIRouter, Depends, Query, Response, status
from pymysql.connections import Connection

from app.db import get_conn
from app.dependencies.auth import CurrentUser, load_session
from app.dependencies.visitor import ensure_visitor_id
from app.errors import AppError
from app.schemas.recommendations import ActivityCreate, RecommendationsOut
from app.services import activity_service, recommendation_service

router = APIRouter(tags=["Recommendations"])


@router.post("/activities", status_code=status.HTTP_204_NO_CONTENT)
def record_view(
    body: ActivityCreate,
    conn: Connection = Depends(get_conn),
    user: CurrentUser | None = Depends(load_session),
    visitor_id: str | None = Depends(ensure_visitor_id),
) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM product WHERE product_id = %s AND status = 'ACTIVE'", (body.product_id,))
        if not cur.fetchone():
            raise AppError(404, "NOT_FOUND", "Không tìm thấy sản phẩm")
    activity_service.record_activity(conn, user.user_id if user else None, visitor_id, body.product_id, "VIEW")


@router.get("/recommendations", response_model=RecommendationsOut)
def list_recommendations(
    response: Response,
    limit: int = Query(default=8, ge=1, le=20),
    exclude_product_id: int | None = Query(default=None, ge=1, le=2**63 - 1, alias="excludeProductId"),
    conn: Connection = Depends(get_conn),
    user: CurrentUser | None = Depends(load_session),
    visitor_id: str | None = Depends(ensure_visitor_id),
) -> RecommendationsOut:
    response.headers["Cache-Control"] = "private, no-store"
    return recommendation_service.get_recommendations(
        conn, user.user_id if user else None, visitor_id, limit, exclude_product_id
    )
