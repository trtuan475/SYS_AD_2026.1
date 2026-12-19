"""Kiểm tra validate_promotion theo hợp đồng C3. Không cần DB: câu SQL của model được thay bằng dữ liệu giả."""

from datetime import datetime
from decimal import Decimal

import pytest

from app.errors import AppError
from app.models import promotion_model
from app.services.promotion_service import validate_promotion

ITEMS = [
    {"product_id": 1, "variant_id": 1, "quantity": 2, "unit_price": 150000},
    {"product_id": 2, "variant_id": 5, "quantity": 1, "unit_price": 50000},
]
SUBTOTAL = 350000


def make_promotion(**overrides) -> dict:
    row = {
        "promotion_id": 3,
        "code": "SALE10",
        "discount_type": "PERCENTAGE",
        "discount_value": Decimal("10.00"),
        "min_order_value": Decimal("0.00"),
        "start_date": datetime(2026, 12, 1, 0, 0, 0),
        "end_date": datetime(2026, 12, 31, 23, 59, 59),
        "is_active": 1,
        "not_started": 0,
        "expired": 0,
    }
    row.update(overrides)
    return row


@pytest.fixture
def fake_db(monkeypatch):
    """fake_db(promotion=..., product_ids=[...]) đặt dữ liệu giả cho model; trả danh sách mã đã tra."""

    def setup(promotion: dict | None, product_ids: list[int] | None = None) -> list[str]:
        looked_up: list[str] = []

        def find_by_code(_conn, code):
            looked_up.append(code)
            return promotion

        monkeypatch.setattr(promotion_model, "find_by_code", find_by_code)
        monkeypatch.setattr(promotion_model, "list_product_ids", lambda _conn, _promotion_id: product_ids or [])
        return looked_up

    return setup


def assert_promo_error(error_code: str, details: dict | None = None, code: str = "SALE10"):
    with pytest.raises(AppError) as exc:
        validate_promotion(None, code, ITEMS, SUBTOTAL)
    assert exc.value.status == 400
    assert exc.value.code == error_code
    if details is not None:
        assert exc.value.details == details


def test_percentage_applies_to_whole_cart(fake_db):
    fake_db(make_promotion())

    result = validate_promotion(None, "SALE10", ITEMS, SUBTOTAL)

    assert result == {
        "promotion_id": 3,
        "code": "SALE10",
        "discount_type": "PERCENTAGE",
        "discount_amount": 35000,
        "eligible_subtotal": 350000,
    }


def test_code_is_trimmed_and_uppercased_before_lookup(fake_db):
    looked_up = fake_db(make_promotion())

    validate_promotion(None, "  sale10 ", ITEMS, SUBTOTAL)

    assert looked_up == ["SALE10"]


def test_percentage_rounds_down(fake_db):
    fake_db(make_promotion())
    items = [{"product_id": 1, "variant_id": 1, "quantity": 3, "unit_price": 111111}]

    result = validate_promotion(None, "SALE10", items, 333333)

    assert result["discount_amount"] == 33333  # 33333,3 làm tròn xuống


def test_fixed_amount_is_capped_at_eligible_subtotal(fake_db):
    fake_db(make_promotion(discount_type="FIXED_AMOUNT", discount_value=Decimal("500000.00")))

    result = validate_promotion(None, "SALE10", ITEMS, SUBTOTAL)

    assert result["discount_amount"] == 350000


def test_fixed_amount_below_subtotal_is_unchanged(fake_db):
    fake_db(make_promotion(discount_type="FIXED_AMOUNT", discount_value=Decimal("50000.00")))

    assert validate_promotion(None, "SALE10", ITEMS, SUBTOTAL)["discount_amount"] == 50000


def test_product_list_limits_discount_to_listed_products(fake_db):
    fake_db(make_promotion(discount_type="FIXED_AMOUNT", discount_value=Decimal("50000.00")), product_ids=[2])

    result = validate_promotion(None, "SALE10", ITEMS, SUBTOTAL)

    assert result["eligible_subtotal"] == 50000
    assert result["discount_amount"] == 50000  # tối đa bằng tiền hàng được áp dụng


def test_unknown_code(fake_db):
    fake_db(None)
    assert_promo_error("PROMO_NOT_FOUND", code="NOPE")


def test_empty_code(fake_db):
    fake_db(None)
    assert_promo_error("PROMO_NOT_FOUND", code="   ")


def test_inactive(fake_db):
    fake_db(make_promotion(is_active=0))
    assert_promo_error("PROMO_INACTIVE")


def test_not_started(fake_db):
    fake_db(make_promotion(not_started=1))
    assert_promo_error("PROMO_NOT_STARTED", {"startDate": "2026-12-01T00:00:00Z"})


def test_expired(fake_db):
    fake_db(make_promotion(expired=1))
    assert_promo_error("PROMO_EXPIRED", {"endDate": "2026-12-31T23:59:59Z"})


def test_min_order_uses_whole_cart(fake_db):
    fake_db(make_promotion(min_order_value=Decimal("400000.00")))
    assert_promo_error("PROMO_MIN_ORDER", {"minOrderValue": 400000, "subtotal": 350000})


def test_min_order_exactly_met_is_valid(fake_db):
    fake_db(make_promotion(min_order_value=Decimal("350000.00")))

    assert validate_promotion(None, "SALE10", ITEMS, SUBTOTAL)["discount_amount"] == 35000


def test_not_applicable_when_cart_has_no_listed_product(fake_db):
    fake_db(make_promotion(), product_ids=[99])
    assert_promo_error("PROMO_NOT_APPLICABLE")


def test_checks_stop_at_first_error_in_contract_order(fake_db):
    # Vừa bị tắt vừa hết hạn: lỗi đầu tiên theo C3 là PROMO_INACTIVE
    fake_db(make_promotion(is_active=0, expired=1))
    assert_promo_error("PROMO_INACTIVE")
