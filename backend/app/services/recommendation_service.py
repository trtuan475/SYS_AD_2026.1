from pymysql.connections import Connection

from app.models import product_model, recommendation_model
from app.schemas.recommendations import RecommendationsOut


def get_recommendations(
    conn: Connection,
    user_id: int | None,
    visitor_id: str | None,
    limit: int = 8,
    exclude_product_id: int | None = None,
) -> RecommendationsOut:
    rows = recommendation_model.list_candidates(conn, user_id, visitor_id, limit, exclude_product_id, personalized=True)
    if rows:
        return RecommendationsOut(
            items=[product_model.format_product_summary(row) for row in rows], source="PERSONALIZED"
        )

    rows = recommendation_model.list_candidates(
        conn, user_id, visitor_id, limit, exclude_product_id, personalized=False
    )
    return RecommendationsOut(items=[product_model.format_product_summary(row) for row in rows], source="BEST_SELLERS")
