"""Kiểm tra bản stub validate_promotion đúng dạng kết quả của hợp đồng C3."""
 
import pytest
 
from app.errors import AppError
from app.services.promotion_service import validate_promotion
 
ITEMS = [
    {"product_id": 1, "variant_id": 1, "quantity": 2, "unit_price": 150000},
    {"product_id": 2, "variant_id": 5, "quantity": 1, "unit_price": 50000},
]
 
 
def test_stub_returns_contract_shape():
    result = validate_promotion(None, " sale15 ", ITEMS, 350000)
 
    assert set(result) == {
        "promotion_id",
        "code",
        "discount_type",
        "discount_amount",
        "eligible_subtotal",
    }
    assert result["code"] == "SALE15"
    assert result["eligible_subtotal"] == 350000
    assert result["discount_amount"] == 35000
    assert isinstance(result["discount_amount"], int)
 
 
@pytest.mark.parametrize("code", ["", "   ", None])
def test_stub_rejects_empty_code(code):
    with pytest.raises(AppError) as exc:
        validate_promotion(None, code, ITEMS, 350000)
 
    assert exc.value.status == 400
    assert exc.value.code == "PROMO_NOT_FOUND"
 