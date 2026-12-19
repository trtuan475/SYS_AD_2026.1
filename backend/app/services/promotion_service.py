"""Logic khuyến mãi (hợp đồng C3, docs/design/module-contracts.md). Module: Lê Hoàng Việt.
 
Ứng với C_PromotionController trong báo cáo. Order (Nguyễn Thế Châu) gọi `validate_promotion`
khi đặt hàng; `POST /promotions/validate` gọi cùng hàm này để hiển thị trước số tiền giảm.
"""
 
from datetime import datetime
 
from pymysql.connections import Connection
 
from app.db import to_vnd
from app.errors import AppError
from app.models import promotion_model
 
# Dòng giỏ: {"product_id", "variant_id", "quantity", "unit_price"}; tiền là số nguyên VND.
CartItem = dict[str, int]
 
 
def _iso_utc(value: datetime) -> str:
    """DB lưu DATETIME theo UTC; API trả ISO 8601."""
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")
 
 
def validate_promotion(conn: Connection, code: str, items: list[CartItem], subtotal: int) -> dict:
    """Kiểm tra mã khuyến mãi và tính số tiền giảm (`validatePromotion` trong báo cáo).
 
    Trả về `{"promotion_id", "code", "discount_type", "discount_amount", "eligible_subtotal"}`.
    Kiểm tra theo thứ tự của C3 và dừng ở lỗi đầu tiên; mọi lỗi là `AppError(400, "PROMO_*")`.
    Hàm chỉ đọc, không begin, commit hay rollback, không khoá dòng `promotion`.
    """
    promotion = promotion_model.find_by_code(conn, (code or "").strip().upper())
    if promotion is None:
        raise AppError(400, "PROMO_NOT_FOUND", "Mã khuyến mãi không tồn tại")
    if not promotion["is_active"]:
        raise AppError(400, "PROMO_INACTIVE", "Mã khuyến mãi đã bị tắt")
    if promotion["not_started"]:
        raise AppError(
            400,
            "PROMO_NOT_STARTED",
            "Mã khuyến mãi chưa bắt đầu",
            {"startDate": _iso_utc(promotion["start_date"])},
        )
    if promotion["expired"]:
        raise AppError(
            400,
            "PROMO_EXPIRED",
            "Mã khuyến mãi đã hết hạn",
            {"endDate": _iso_utc(promotion["end_date"])},
        )
 
    # So với cả giỏ, không chỉ các dòng được áp dụng
    min_order_value = to_vnd(promotion["min_order_value"])
    if subtotal < min_order_value:
        raise AppError(
            400,
            "PROMO_MIN_ORDER",
            "Đơn hàng chưa đạt giá trị tối thiểu để dùng mã",
            {"minOrderValue": min_order_value, "subtotal": subtotal},
        )
 
    # Không có dòng nào trong promotion_product thì mọi dòng giỏ đều được áp dụng
    product_ids = set(promotion_model.list_product_ids(conn, promotion["promotion_id"]))
    if product_ids:
        eligible_items = [item for item in items if item["product_id"] in product_ids]
        if not eligible_items:
            raise AppError(400, "PROMO_NOT_APPLICABLE", "Mã khuyến mãi không áp dụng cho sản phẩm trong giỏ hàng")
    else:
        eligible_items = items
 
    eligible_subtotal = sum(item["unit_price"] * item["quantity"] for item in eligible_items)
    discount_value = to_vnd(promotion["discount_value"])
    if promotion["discount_type"] == "PERCENTAGE":
        discount_amount = eligible_subtotal * discount_value // 100  # làm tròn xuống
    else:
        discount_amount = min(discount_value, eligible_subtotal)  # không giảm quá tiền hàng được áp dụng
 
    return {
        "promotion_id": promotion["promotion_id"],
        "code": promotion["code"],
        "discount_type": promotion["discount_type"],
        "discount_amount": discount_amount,
        "eligible_subtotal": eligible_subtotal,
    }
