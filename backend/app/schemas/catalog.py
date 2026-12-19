from datetime import datetime
from typing import Literal

from pydantic import Field, field_validator

from app.schemas.base import CamelModel


class CategoryCreate(CamelModel):
    name: str
    description: str | None = None

    @field_validator("name")
    @classmethod
    def _name(cls, value: str) -> str:
        value = value.strip()
        if not 1 <= len(value) <= 100:
            raise ValueError("Tên danh mục từ 1–100 ký tự")
        return value

    @field_validator("description")
    @classmethod
    def _description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if len(value) > 500:
            raise ValueError("Mô tả tối đa 500 ký tự")
        return value or None


class CategoryOut(CamelModel):
    category_id: int
    name: str
    description: str | None = None
    status: Literal["ACTIVE", "INACTIVE"]


class CategoryListResponse(CamelModel):
    data: list[CategoryOut]


class VariantInput(CamelModel):
    size: str
    color: str
    price: int = Field(gt=0)
    initial_stock: int = Field(default=0, ge=0)

    @field_validator("size", "color")
    @classmethod
    def _strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Không được để trống")
        return value


class ProductInput(CamelModel):
    category_id: int = Field(gt=0)
    name: str
    description: str | None = None
    base_price: int = Field(gt=0)
    images: list[str] = Field(default_factory=list)
    status: Literal["ACTIVE", "INACTIVE"] = "ACTIVE"
    variants: list[VariantInput] = Field(min_length=1)

    @field_validator("name")
    @classmethod
    def _name(cls, value: str) -> str:
        value = value.strip()
        if not 3 <= len(value) <= 200:
            raise ValueError("Tên sản phẩm từ 3–200 ký tự")
        return value


class ProductVariantOut(CamelModel):
    variant_id: int
    product_id: int
    size: str
    color: str
    price: int
    quantity: int
    reserved_quantity: int
    available_quantity: int


class ProductSummaryOut(CamelModel):
    product_id: int
    category_id: int
    category_name: str
    name: str
    base_price: int
    images: list[str]
    status: Literal["ACTIVE", "INACTIVE"]
    in_stock: bool


class ProductDetailOut(ProductSummaryOut):
    description: str | None = None
    created_at: datetime
    variants: list[ProductVariantOut]


class ProductListResponse(CamelModel):
    data: list[ProductSummaryOut]
    page: int
    limit: int
    total: int


class UploadImageResponse(CamelModel):
    url: str


class InventoryUpdateRequest(CamelModel):
    quantity: int = Field(ge=0)


class InventoryItemOut(CamelModel):
    inventory_id: int
    variant_id: int
    product_id: int
    product_name: str
    size: str
    color: str
    quantity: int
    reserved_quantity: int
    available_quantity: int
    updated_at: datetime


class InventoryListResponse(CamelModel):
    data: list[InventoryItemOut]
    page: int
    limit: int
    total: int
