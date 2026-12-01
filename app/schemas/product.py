from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.category import CategoryResponse


class ProductBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=180)
    slug: str = Field(..., min_length=2, max_length=200)
    sku: str = Field(..., min_length=2, max_length=64)
    short_description: str = Field(..., max_length=320)
    description: str
    price: float = Field(..., gt=0)
    compare_at_price: Optional[float] = Field(None, gt=0)
    flower_type: str = Field(..., max_length=80)
    occasion: str = Field(..., max_length=80)
    color: str = Field(..., max_length=80)
    stock_quantity: int = Field(default=20, ge=0)
    is_featured: bool = False
    is_bestseller: bool = False
    is_seasonal: bool = False
    stems_included: List[str] = Field(default_factory=list)
    care_instructions: List[str] = Field(default_factory=list)
    image_url: str
    gallery_images: List[str] = Field(default_factory=list)
    category_id: int


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=180)
    short_description: Optional[str] = Field(None, max_length=320)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    compare_at_price: Optional[float] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    is_featured: Optional[bool] = None
    is_bestseller: Optional[bool] = None
    is_seasonal: Optional[bool] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: int
    is_active: bool
    rating: float
    review_count: int
    created_at: datetime
    category: Optional[CategoryResponse] = None

    model_config = ConfigDict(from_attributes=True)


class ProductListResponse(BaseModel):
    items: List[ProductResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
