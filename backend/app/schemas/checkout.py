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


class ShipmentUpdate(CamelModel):
    carrier: str | None = Field(default=None, max_length=100)
    tracking_number: str | None = Field(default=None, max_length=150)
    delivery_status: Literal["SHIPPED", "IN_TRANSIT", "DELIVERY_FAILED", "DELIVERED"] | None = None
    estimated_delivery: datetime | None = None


class PaymentRetry(CamelModel):
    payment_method: Literal["VNPAY", "MOMO"]


class OrderItemOut(CamelModel):
    order_item_id: int | None = None
    variant_id: int
    product_name: str
    size: str
    color: str
    quantity: int
    unit_price: int
    line_total: int


class PaymentOut(CamelModel):
    payment_id: int | None = None
    gateway: str = Field(serialization_alias="paymentGateway")
    amount: int
    payment_status: str
    merchant_transaction_ref: str
    provider_transaction_ref: str | None = None
    created_at: datetime
    paid_at: datetime | None = None


class ShipmentOut(CamelModel):
    shipment_id: int | None = None
    carrier: str | None = None
    tracking_number: str | None = None
    delivery_status: str | None = None
    estimated_delivery: datetime | None = None
    shipped_at: datetime | None = None
    delivered_at: datetime | None = None


class OrderOut(CamelModel):
    order_id: int
    user_id: int | None = None
    recipient_name: str
    shipping_address: str
    contact_phone: str
    delivery_note: str | None = None
    subtotal: int
    discount_amount: int
    shipping_fee: int
    total_amount: int
    order_status: str
    payment_status: str = "PENDING"
    expires_at: datetime | None = None
    created_at: datetime
    updated_at: datetime | None = None
    items: list[OrderItemOut] = Field(default_factory=list)
    payments: list[PaymentOut] = Field(default_factory=list)
    shipment: ShipmentOut | None = None


class PageMeta(CamelModel):
    page: int
    limit: int
    total: int


class OrderPage(CamelModel):
    items: list[OrderOut]
    meta: PageMeta


class CheckoutResponse(CamelModel):
    order: OrderOut
    payment_url: str


class PaymentRetryResponse(CamelModel):
    payment_url: str
    merchant_transaction_ref: str


class OrderTrackingResponse(CamelModel):
    order: OrderOut
    shipment: ShipmentOut | None = None


class PaymentStatusOut(CamelModel):
    merchant_transaction_ref: str
    payment_status: str
    order_status: str
    provider_transaction_ref: str | None = None
    amount: int
