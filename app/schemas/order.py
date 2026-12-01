from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ShippingAddress(BaseModel):
    line1: str = Field(..., min_length=3, max_length=200)
    line2: Optional[str] = Field(None, max_length=200)
    city: str = Field(..., min_length=2, max_length=100)
    state: str = Field(..., min_length=2, max_length=100)
    postal_code: str = Field(..., min_length=3, max_length=30)
    country: str = Field(default="United States", min_length=2, max_length=100)


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., ge=1, le=50)
    customization: dict[str, Any] = Field(default_factory=dict)


class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=160)
    customer_email: EmailStr
    customer_phone: str = Field(..., min_length=6, max_length=40)
    shipping_address: ShippingAddress
    delivery_date: str = Field(..., min_length=8, max_length=30)
    delivery_window: str = Field(..., min_length=3, max_length=60)
    gift_note: Optional[str] = Field(None, max_length=500)
    promo_code: Optional[str] = Field(None, max_length=60)
    payment_intent_id: Optional[str] = Field(None, max_length=160)
    items: Optional[List[OrderItemCreate]] = None


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    product_image: str
    quantity: int
    unit_price: float
    customization: dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    id: int
    order_number: str
    customer_name: str
    customer_email: EmailStr
    customer_phone: str
    shipping_address: dict[str, Any]
    delivery_date: str
    delivery_window: str
    gift_note: Optional[str] = None
    subtotal: float
    discount_amount: float
    shipping_cost: float
    total_amount: float
    promo_code: Optional[str] = None
    status: str
    payment_status: str
    payment_intent_id: Optional[str] = None
    created_at: datetime
    items: List[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)
