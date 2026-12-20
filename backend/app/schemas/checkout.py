from datetime import datetime
from typing import Literal

from pydantic import Field

from app.schemas.base import CamelModel


class CartItemCreate(CamelModel):
    variant_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=99)


class CartItemUpdate(CamelModel):
    quantity: int = Field(ge=0, le=99)


class CartItemOut(CamelModel):
    cart_item_id: int
    variant_id: int
    product_id: int
    product_name: str
    size: str
    color: str
    quantity: int
    unit_price: int
    line_total: int
    available_quantity: int


class CartOut(CamelModel):
    cart_id: int
    items: list[CartItemOut]
    subtotal: int


class OrderCreate(CamelModel):
    recipient_name: str = Field(min_length=1, max_length=120)
    shipping_address: str = Field(min_length=5, max_length=500)
    contact_phone: str = Field(min_length=8, max_length=20)
    delivery_note: str | None = Field(default=None, max_length=500)
    promotion_code: str | None = Field(default=None, min_length=4, max_length=20)
    payment_method: Literal["VNPAY", "MOMO"]


class OrderUpdate(CamelModel):
    recipient_name: str = Field(min_length=1, max_length=120)
    shipping_address: str = Field(min_length=5, max_length=500)
    contact_phone: str = Field(min_length=8, max_length=20)
    delivery_note: str | None = Field(default=None, max_length=500)


class OrderStatusUpdate(CamelModel):
    status: Literal["CONFIRMED", "SHIPPING", "DELIVERED", "CANCELLED"]
    carrier: str | None = Field(default=None, max_length=100)
    tracking_number: str | None = Field(default=None, max_length=150)


class PaymentRetry(CamelModel):
    payment_method: Literal["VNPAY", "MOMO"]


class OrderItemOut(CamelModel):
    variant_id: int
    product_name: str
    size: str
    color: str
    quantity: int
    unit_price: int
    line_total: int


class PaymentOut(CamelModel):
    gateway: str
    amount: int
    payment_status: str
    merchant_transaction_ref: str
    created_at: datetime


class OrderOut(CamelModel):
    order_id: int
    recipient_name: str
    shipping_address: str
    contact_phone: str
    delivery_note: str | None
    subtotal: int
    discount_amount: int
    shipping_fee: int
    total_amount: int
    order_status: str
    expires_at: datetime | None
    created_at: datetime
    items: list[OrderItemOut] = []
    payments: list[PaymentOut] = []
    shipment: dict | None = None
