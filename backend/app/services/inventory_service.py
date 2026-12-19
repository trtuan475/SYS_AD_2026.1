from pymysql.connections import Connection

from app.errors import AppError
from app.models import inventory_model


def list_inventory(
    conn: Connection, *, low_stock_only: bool = False, threshold: int = 5, page: int = 1, limit: int = 20
) -> tuple[list[dict], int]:
    return inventory_model.list_inventory(
        conn, low_stock_only=low_stock_only, threshold=threshold, page=page, limit=limit
    )


def get_stock(conn: Connection, variant_id: int) -> dict:
    item = inventory_model.find_by_variant_id(conn, variant_id)
    if item is None:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy tồn kho của biến thể")
    return item


def update_stock(conn: Connection, variant_id: int, quantity: int) -> dict:
    item = inventory_model.find_by_variant_id(conn, variant_id, for_update=True)
    if item is None:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy tồn kho của biến thể")
    if quantity < item["reserved_quantity"]:
        raise AppError(
            409,
            "STOCK_BELOW_RESERVED",
            "Không thể đặt tổng tồn kho thấp hơn số lượng đang giữ cho đơn chờ thanh toán",
            {"reservedQuantity": item["reserved_quantity"]},
        )
    inventory_model.update_quantity(conn, variant_id, quantity)
    return inventory_model.find_by_variant_id(conn, variant_id)


def _normalize_items(items: list[dict]) -> list[tuple[int, int]]:
    merged: dict[int, int] = {}
    for item in items:
        vid = int(item["variant_id"] if "variant_id" in item else item["variantId"])
        qty = int(item["quantity"])
        if qty <= 0:
            raise AppError(400, "VALIDATION_ERROR", "Số lượng phải lớn hơn 0")
        merged[vid] = merged.get(vid, 0) + qty
    # Sắp xếp theo variant_id tăng dần để tránh deadlock khi khoá nhiều dòng cùng lúc
    return sorted(merged.items(), key=lambda x: x[0])


def reserve_stock(conn: Connection, items: list[dict]) -> None:
    """Giữ hàng trong transaction tạo đơn PENDING (Cách B: reserved_quantity += qty)."""
    for variant_id, qty in _normalize_items(items):
        row = inventory_model.find_by_variant_id(conn, variant_id, for_update=True)
        if row is None:
            raise AppError(404, "NOT_FOUND", "Không tìm thấy biến thể sản phẩm", {"variantId": variant_id})
        if row["available_quantity"] < qty:
            raise AppError(
                409,
                "OUT_OF_STOCK",
                "Sản phẩm đã hết hàng hoặc không đủ số lượng",
                {"variantId": variant_id, "available": row["available_quantity"], "requested": qty},
            )
        inventory_model.adjust_reserved(conn, variant_id, qty)


def release_stock(conn: Connection, items: list[dict]) -> None:
    """Nhả hàng khi đơn PENDING bị huỷ hoặc thanh toán thất bại/hết hạn."""
    for variant_id, qty in _normalize_items(items):
        row = inventory_model.find_by_variant_id(conn, variant_id, for_update=True)
        if row is None:
            raise AppError(404, "NOT_FOUND", "Không tìm thấy biến thể sản phẩm", {"variantId": variant_id})
        if row["reserved_quantity"] < qty:
            raise AppError(409, "INVALID_STOCK_RELEASE", "Số lượng nhả vượt quá số đang giữ", {"variantId": variant_id})
        inventory_model.adjust_reserved(conn, variant_id, -qty)


def commit_stock(conn: Connection, items: list[dict]) -> None:
    """Chốt trừ kho khi thanh toán thành công (quantity -= qty, reserved_quantity -= qty)."""
    for variant_id, qty in _normalize_items(items):
        row = inventory_model.find_by_variant_id(conn, variant_id, for_update=True)
        if row is None:
            raise AppError(404, "NOT_FOUND", "Không tìm thấy biến thể sản phẩm", {"variantId": variant_id})
        if row["reserved_quantity"] < qty or row["quantity"] < qty:
            raise AppError(409, "INVALID_STOCK_COMMIT", "Tồn kho không hợp lệ để chốt đơn", {"variantId": variant_id})
        inventory_model.commit_deduction(conn, variant_id, qty)
