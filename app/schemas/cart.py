from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class BouquetCustomization(BaseModel):
    size: Literal["Classic", "Deluxe", "Grand"] = "Classic"
    wrapping: Literal["Cream Belgian Linen", "Blush Silk", "Sage Artisan Kraft"] = "Cream Belgian Linen"
    include_vase: bool = False
    gift_message: Optional[str] = Field(None, max_length=280)


class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1, le=50)
    customization: BouquetCustomization = Field(default_factory=BouquetCustomization)


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=0, le=50)


class CartItemProductSummary(BaseModel):
    id: int
    name: str
    slug: str
    image_url: str
    stock_quantity: int
    flower_type: str

    model_config = ConfigDict(from_attributes=True)


class CartItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float
    line_total: float
    customization: BouquetCustomization
    product: CartItemProductSummary


class CartResponse(BaseModel):
    session_id: str
    items: list[CartItemResponse]
    item_count: int
    subtotal: float
    discount_amount: float
    shipping_cost: float
    free_shipping_threshold: float
    total: float
    promo_code: Optional[str] = None


class ApplyPromoRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=60)
