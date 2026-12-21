"""Logic đánh giá sản phẩm (U9). Module: Lê Hoàng Việt.

Ứng với C_ReviewController trong báo cáo: checkReviewEligibility(), validateReview(),
submitReview(), getProductReviews(). Điều kiện được đánh giá theo hợp đồng C4.
"""

from decimal import ROUND_HALF_UP, Decimal
from html.parser import HTMLParser

import pymysql
from pymysql.connections import Connection

from app.dependencies.auth import CurrentUser
from app.errors import AppError
from app.models import review_model
from app.schemas.reviews import ReviewInput


class _TextOnly(HTMLParser):
    """Giữ chữ, bỏ thẻ HTML; nội dung trong <script> và <style> bị bỏ luôn."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def clean_comment(comment: str | None) -> str | None:
    """Bỏ thẻ HTML khỏi nhận xét; rỗng thì trả None.

    Chỉ dùng HTMLParser: `<500k`, `< size`, `>_<` được coi là chữ thường và giữ nguyên. Mã hoá kiểu
    `&lt;img&gt;` sau khi giải mã chỉ còn là chữ; frontend hiển thị dạng văn bản nên không chạy được.
    """
    if comment is None:
        return None
    parser = _TextOnly()
    parser.feed(comment)
    parser.close()
    return "".join(parser.parts).strip() or None


def _review_dict(row: dict) -> dict:
    return {
        "review_id": row["review_id"],
        "product_id": row["product_id"],
        "rating": row["rating"],
        "comment": row["comment"],
        "author_name": row["author_name"],
        "created_at": row["created_at"],
    }


def _require_product(conn: Connection, product_id: int) -> None:
    if not review_model.product_exists(conn, product_id):
        raise AppError(404, "NOT_FOUND", "Không tìm thấy sản phẩm")


# ---- getProductReviews: review đã duyệt và điểm trung bình của một sản phẩm ----


def get_product_reviews(conn: Connection, product_id: int, page: int, limit: int) -> dict:
    _require_product(conn, product_id)
    counts = review_model.rating_counts(conn, product_id)
    total = sum(counts.values())
    average = 0.0
    if total:
        # Làm tròn kiểu thông thường (4,25 thành 4,3); round() của Python làm tròn về số chẵn (4,2)
        points = Decimal(sum(star * n for star, n in counts.items()))
        average = float((points / total).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    rows = review_model.list_approved(conn, product_id, limit, (page - 1) * limit)
    return {
        "items": [_review_dict(row) for row in rows],
        "summary": {
            "average_rating": average,
            "total_reviews": total,
            "rating_counts": {str(star): n for star, n in counts.items()},
        },
        "meta": {"page": page, "limit": limit, "total": total},
    }


# ---- checkReviewEligibility: từng sản phẩm của một đơn ----


def check_review_eligibility(conn: Connection, user: CurrentUser, order_id: int) -> dict:
    """Mỗi sản phẩm của đơn: đã đánh giá thì ALREADY_REVIEWED (kèm review), đơn chưa DELIVERED thì
    ORDER_NOT_DELIVERED, còn lại được đánh giá. Đơn không tồn tại hoặc của người khác: 404."""
    order = review_model.find_order(conn, order_id)
    if order is None or order["user_id"] != user.user_id:
        raise AppError(404, "ORDER_NOT_FOUND", "Không tìm thấy đơn hàng")

    items = []
    for product in review_model.list_order_products(conn, order_id):
        existing = review_model.find_user_review(conn, user.user_id, product["product_id"])
        item = {**product, "can_review": False, "reason": None, "existing_review": None}
        if existing is not None:
            item["reason"] = "ALREADY_REVIEWED"
            item["existing_review"] = _review_dict(existing)
        elif order["order_status"] != "DELIVERED":
            item["reason"] = "ORDER_NOT_DELIVERED"
        else:
            item["can_review"] = True
        items.append(item)
    return {"order_id": order_id, "items": items}


# ---- submitReview ----


def submit_review(conn: Connection, user: CurrentUser, data: ReviewInput) -> dict:
    """Kiểm tra lại quyền đánh giá ở server rồi lưu review APPROVED. Bên gọi bọc transaction."""
    _require_product(conn, data.product_id)
    if not review_model.has_delivered_purchase(conn, user.user_id, data.product_id):
        raise AppError(409, "REVIEW_NOT_ELIGIBLE", "Chỉ đánh giá được sản phẩm trong đơn hàng đã giao")
    if review_model.find_user_review(conn, user.user_id, data.product_id) is not None:
        raise AppError(409, "REVIEW_ALREADY_EXISTS", "Bạn đã đánh giá sản phẩm này")
    try:
        review_id = review_model.insert(conn, user.user_id, data.product_id, data.rating, clean_comment(data.comment))
    except pymysql.err.IntegrityError as exc:
        # Hai request cùng lúc: UNIQUE (user_id, product_id) chặn request thứ hai
        raise AppError(409, "REVIEW_ALREADY_EXISTS", "Bạn đã đánh giá sản phẩm này") from exc
    return _review_dict(review_model.find_by_id(conn, review_id))
