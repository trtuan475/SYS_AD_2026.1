"""Dịch vụ khuyến mãi (hợp đồng C3, docs/design/module-contracts.md). Module: Lê Hoàng Việt.
 
BẢN STUB (CP2): đúng chữ ký và dạng kết quả của C3, trả dữ liệu giả hợp lệ để Order
(Nguyễn Thế Châu) và `POST /promotions/validate` code song song. Chưa đọc DB và chưa
kiểm tra mã; bản thật thay vào ở CP3, giữ nguyên chữ ký.
"""
 
from pymysql.connections import Connection
 
from app.errors import AppError
 
# Dòng giỏ: {"product_id", "variant_id", "quantity", "unit_price"}; tiền là số nguyên VND.
CartItem = dict[str, int]
 
# Chỉ dùng cho bản stub: giảm cố định 10% trên các dòng giỏ.
STUB_DISCOUNT_PERCENT = 10
 
 
def validate_promotion(conn: Connection, code: str, items: list[CartItem], subtotal: int) -> dict:
    """Kiểm tra mã khuyến mãi và tính số tiền giảm (`validatePromotion` trong báo cáo).
 
    Trả về dict `{"promotion_id", "code", "discount_type", "discount_amount",
    "eligible_subtotal"}`. Lỗi nghiệp vụ ném `AppError(400, "PROMO_*", ...)`. Hàm chỉ đọc,
    không begin, commit hay rollback (bên gọi bọc transaction).
 
    Stub: mã rỗng thì `PROMO_NOT_FOUND`, còn lại coi là hợp lệ, giảm 10% trên toàn bộ giỏ.
    """
    normalized = (code or "").strip().upper()
    if not normalized:
        raise AppError(400, "PROMO_NOT_FOUND", "Mã khuyến mãi không tồn tại")
 
    eligible_subtotal = sum(item["unit_price"] * item["quantity"] for item in items)
    return {
        "promotion_id": 1,
        "code": normalized,
        "discount_type": "PERCENTAGE",
        "discount_amount": eligible_subtotal * STUB_DISCOUNT_PERCENT // 100,
        "eligible_subtotal": eligible_subtotal,
    }