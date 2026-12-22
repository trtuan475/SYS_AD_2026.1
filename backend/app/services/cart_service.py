import logging

from app.errors import AppError
from app.models import checkout_model as model
from app.services import activity_service

logger = logging.getLogger(__name__)


def get_cart(conn, user_id):
    return model.cart_detail(conn, user_id)


def add_item(conn, user_id, variant_id, quantity):
    try:
        product_id = model.add_cart_item(conn, user_id, variant_id, quantity)
    except ValueError as e:
        if str(e) == "OUT_OF_STOCK":
            raise AppError(409, "OUT_OF_STOCK", "Số lượng yêu cầu vượt quá tồn kho") from e
        raise AppError(404, "NOT_FOUND", "Biến thể không tồn tại hoặc đã ngừng kinh doanh") from e
    cart = model.cart_detail(conn, user_id)
    try:
        activity_service.record_activity(conn, user_id, None, product_id, "ADD_TO_CART")
    except Exception:
        logger.exception("Không ghi được ADD_TO_CART cho sản phẩm %s", product_id)
    return cart


def update_item(conn, user_id, item_id, quantity):
    try:
        model.update_cart_item(conn, user_id, item_id, quantity)
    except LookupError as e:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy sản phẩm trong giỏ hàng") from e
    except ValueError as e:
        raise AppError(409, "OUT_OF_STOCK", "Số lượng yêu cầu vượt quá tồn kho") from e
    return model.cart_detail(conn, user_id)


def remove_item(conn, user_id, item_id):
    return update_item(conn, user_id, item_id, 0)


def get_cart_items(conn, user_id):
    """C3: trả các dòng giỏ theo hợp đồng promotion_service.validate_promotion."""
    rows = model.get_cart_rows_for_checkout(conn, user_id, lock=True)
    return [
        {
            "product_id": int(item["product_id"]),
            "variant_id": int(item["variant_id"]),
            "quantity": int(item["quantity"]),
            "unit_price": int(item["unit_price"]),
        }
        for item in rows
    ]


def clear_cart(conn, user_id: int):
    model.clear_cart(conn, user_id)
