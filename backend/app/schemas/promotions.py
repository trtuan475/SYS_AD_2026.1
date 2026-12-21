"""Schema của Promotion (A4) và POST /promotions/validate, theo Promotion, PromotionInput,
PromotionValidation trong openapi.yaml. Tiền là số nguyên VND."""

import re
from datetime import UTC, datetime
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.base import CamelModel

CODE_RE = re.compile(r"^[A-Z0-9]{4,20}$")
MAX_VND = 9_999_999_999  # vừa với DECIMAL(12,2)

DiscountType = Literal["PERCENTAGE", "FIXED_AMOUNT"]
PromotionState = Literal["INACTIVE", "SCHEDULED", "RUNNING", "EXPIRED"]


def _to_naive_utc(value: datetime) -> datetime:
    """DB lưu DATETIME theo UTC. Giờ có múi giờ thì đổi sang UTC; không có thì coi là UTC."""
    if value.tzinfo is not None:
        value = value.astimezone(UTC).replace(tzinfo=None)
    return value


class PromotionInput(CamelModel):
    name: str
    code: str
    discount_type: DiscountType
    discount_value: int = Field(ge=1, le=MAX_VND)
    min_order_value: int = Field(default=0, ge=0, le=MAX_VND)
    product_ids: list[int] = Field(default_factory=list)
    start_date: datetime
    end_date: datetime
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def _name(cls, value: str) -> str:
        value = value.strip()
        if not 1 <= len(value) <= 150:
            raise ValueError("Tên khuyến mãi từ 1–150 ký tự")
        return value

    @field_validator("code")
    @classmethod
    def _code(cls, value: str) -> str:
        value = value.strip()
        if not CODE_RE.fullmatch(value):
            raise ValueError("Mã gồm chữ in hoa và số, 4–20 ký tự")
        return value

    @field_validator("product_ids")
    @classmethod
    def _product_ids(cls, value: list[int]) -> list[int]:
        if any(product_id < 1 for product_id in value):
            raise ValueError("Mã sản phẩm không hợp lệ")
        return list(dict.fromkeys(value))  # bỏ trùng, giữ thứ tự

    @field_validator("start_date", "end_date")
    @classmethod
    def _dates(cls, value: datetime) -> datetime:
        return _to_naive_utc(value)

    @model_validator(mode="after")
    def _rules(self) -> "PromotionInput":
        if self.discount_type == "PERCENTAGE" and self.discount_value > 100:
            raise ValueError("Giảm theo phần trăm tối đa 100")
        if self.end_date <= self.start_date:
            raise ValueError("Ngày kết thúc phải sau ngày bắt đầu")
        return self


class PromotionStatusRequest(CamelModel):
    is_active: bool


class ValidatePromotionRequest(CamelModel):
    code: str = Field(max_length=20)


class PromotionOut(CamelModel):
    promotion_id: int
    name: str
    code: str
    discount_type: DiscountType
    discount_value: int
    min_order_value: int
    product_ids: list[int]
    start_date: datetime
    end_date: datetime
    is_active: bool
    state: PromotionState
    used_count: int


class PromotionResponse(CamelModel):
    promotion: PromotionOut


class PageMeta(CamelModel):
    page: int
    limit: int
    total: int


class PromotionListResponse(CamelModel):
    items: list[PromotionOut]
    meta: PageMeta


class PromotionValidationOut(CamelModel):
    promotion_id: int
    code: str
    discount_type: DiscountType
    discount_amount: int
    eligible_subtotal: int
    subtotal: int
    total_before_shipping: int
