"""Logic khuyến mãi (hợp đồng C3, docs/design/module-contracts.md). Module: Lê Hoàng Việt.

Ứng với C_PromotionController trong báo cáo. Order (Nguyễn Thế Châu) gọi `validate_promotion`
khi đặt hàng; `POST /promotions/validate` gọi cùng hàm này để hiển thị trước số tiền giảm.
"""

from datetime import UTC, datetime

import pymysql
from pymysql.connections import Connection

from app.db import to_vnd
from app.errors import AppError
from app.models import promotion_model
from app.schemas.promotions import PromotionInput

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


# ---- Quản lý khuyến mãi (A4) ----


def _utc(value: datetime) -> datetime:
    """DB lưu UTC không kèm múi giờ; API trả ISO 8601 có `Z` để trình duyệt không hiểu nhầm giờ địa phương."""
    return value.replace(tzinfo=UTC)


def _promotion_dict(row: dict, product_ids: list[int]) -> dict:
    return {
        "promotion_id": row["promotion_id"],
        "name": row["name"],
        "code": row["code"],
        "discount_type": row["discount_type"],
        "discount_value": to_vnd(row["discount_value"]),
        "min_order_value": to_vnd(row["min_order_value"]),
        "product_ids": product_ids,
        "start_date": _utc(row["start_date"]),
        "end_date": _utc(row["end_date"]),
        "is_active": bool(row["is_active"]),
        "state": row["state"],
        "used_count": row["used_count"],
    }


def list_promotions(conn: Connection, state: str | None, q: str | None, page: int, limit: int) -> dict:
    rows, total = promotion_model.search(conn, state, (q or "").strip() or None, limit, (page - 1) * limit)
    product_ids = promotion_model.product_ids_by_promotion(conn, [row["promotion_id"] for row in rows])
    return {
        "items": [_promotion_dict(row, product_ids[row["promotion_id"]]) for row in rows],
        "meta": {"page": page, "limit": limit, "total": total},
    }


def get_promotion(conn: Connection, promotion_id: int) -> dict:
    row = promotion_model.find_by_id(conn, promotion_id)
    if row is None:
        raise AppError(404, "PROMOTION_NOT_FOUND", "Không tìm thấy khuyến mãi")
    return _promotion_dict(row, promotion_model.product_ids_by_promotion(conn, [promotion_id])[promotion_id])


def _values(data: PromotionInput) -> dict:
    return {
        "name": data.name,
        "code": data.code,
        "discount_type": data.discount_type,
        "discount_value": data.discount_value,
        "min_order_value": data.min_order_value,
        "start_date": data.start_date,
        "end_date": data.end_date,
        "is_active": int(data.is_active),
    }


def _check_code_and_products(conn: Connection, data: PromotionInput, exclude_id: int | None) -> None:
    if promotion_model.code_exists(conn, data.code, exclude_id):
        raise AppError(409, "PROMO_CODE_TAKEN", "Mã khuyến mãi đã tồn tại")
    missing = promotion_model.missing_product_ids(conn, data.product_ids)
    if missing:
        raise AppError(400, "VALIDATION_ERROR", "Có sản phẩm không tồn tại", {"productIds": missing})


def create_promotion(conn: Connection, data: PromotionInput) -> dict:
    """Tạo khuyến mãi và danh sách sản phẩm áp dụng. Bên gọi bọc transaction."""
    _check_code_and_products(conn, data, None)
    try:
        promotion_id = promotion_model.insert(conn, _values(data))
    except pymysql.err.IntegrityError as exc:
        # Hai request cùng lúc cùng mã: UNIQUE (code) chặn request thứ hai
        raise AppError(409, "PROMO_CODE_TAKEN", "Mã khuyến mãi đã tồn tại") from exc
    promotion_model.replace_products(conn, promotion_id, data.product_ids)
    return get_promotion(conn, promotion_id)


def update_promotion(conn: Connection, promotion_id: int, data: PromotionInput) -> dict:
    """Sửa khuyến mãi; danh sách sản phẩm gửi lên thay thế hoàn toàn danh sách cũ.
    Không ảnh hưởng đơn đã đặt vì đơn đã lưu `discount_amount`."""
    get_promotion(conn, promotion_id)
    _check_code_and_products(conn, data, promotion_id)
    try:
        promotion_model.update(conn, promotion_id, _values(data))
    except pymysql.err.IntegrityError as exc:
        raise AppError(409, "PROMO_CODE_TAKEN", "Mã khuyến mãi đã tồn tại") from exc
    promotion_model.replace_products(conn, promotion_id, data.product_ids)
    return get_promotion(conn, promotion_id)


def set_promotion_active(conn: Connection, promotion_id: int, is_active: bool) -> dict:
    """Bật hoặc tắt khuyến mãi (`setActiveStatus`); không xoá cứng (F0)."""
    get_promotion(conn, promotion_id)
    promotion_model.set_active(conn, promotion_id, is_active)
    return get_promotion(conn, promotion_id)


# ---- POST /promotions/validate: xem trước số tiền giảm cho giỏ hiện tại ----


def validate_promotion_for_cart(conn: Connection, user_id: int, code: str) -> dict:
    """Lấy giỏ của khách rồi gọi `validate_promotion` (C3). Không giữ chỗ mã: đặt hàng kiểm tra lại."""
    rows = promotion_model.get_cart_items(conn, user_id)
    if not rows:
        raise AppError(400, "CART_EMPTY", "Giỏ hàng trống")
    items = [
        {
            "product_id": row["product_id"],
            "variant_id": row["variant_id"],
            "quantity": row["quantity"],
            "unit_price": to_vnd(row["unit_price"]),
        }
        for row in rows
    ]
    subtotal = sum(item["unit_price"] * item["quantity"] for item in items)
    result = validate_promotion(conn, code, items, subtotal)
    return {**result, "subtotal": subtotal, "total_before_shipping": subtotal - result["discount_amount"]}
