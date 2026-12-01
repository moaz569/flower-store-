import math
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_admin_user
from app.db.session import get_db
from app.models.category import Category
from app.models.product import Product
from app.models.user import User
from app.schemas.product import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
)

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/filters")
def get_filter_options(db: Session = Depends(get_db)) -> dict:
    """Return available filter facets for the Shop page."""
    products = db.query(Product).filter(Product.is_active.is_(True)).all()
    flower_types = sorted({p.flower_type for p in products})
    occasions = sorted({p.occasion for p in products})
    colors = sorted({p.color for p in products})
    prices = [p.price for p in products] or [0.0]
    return {
        "flower_types": flower_types,
        "occasions": occasions,
        "colors": colors,
        "min_price": min(prices),
        "max_price": max(prices),
    }


@router.get("", response_model=ProductListResponse)
def list_products(
    category: Optional[str] = Query(default=None, description="Category slug"),
    flower_type: Optional[str] = Query(default=None),
    occasion: Optional[str] = Query(default=None),
    color: Optional[str] = Query(default=None),
    min_price: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    is_featured: Optional[bool] = Query(default=None),
    is_bestseller: Optional[bool] = Query(default=None),
    is_seasonal: Optional[bool] = Query(default=None),
    search: Optional[str] = Query(default=None),
    sort_by: str = Query(default="featured", pattern="^(featured|price_asc|price_desc|rating|newest)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
) -> ProductListResponse:
    """Browse, filter, search, and sort floral products."""
    query = (
        db.query(Product)
        .options(joinedload(Product.category))
        .filter(Product.is_active.is_(True))
    )

    if category:
        query = query.join(Category).filter(Category.slug == category)
    if flower_type:
        query = query.filter(Product.flower_type.ilike(flower_type))
    if occasion:
        query = query.filter(Product.occasion.ilike(occasion))
    if color:
        query = query.filter(Product.color.ilike(color))
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)
    if is_featured is not None:
        query = query.filter(Product.is_featured.is_(is_featured))
    if is_bestseller is not None:
        query = query.filter(Product.is_bestseller.is_(is_bestseller))
    if is_seasonal is not None:
        query = query.filter(Product.is_seasonal.is_(is_seasonal))
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Product.name.ilike(pattern),
                Product.short_description.ilike(pattern),
                Product.flower_type.ilike(pattern),
                Product.occasion.ilike(pattern),
            )
        )

    sort_map = {
        "featured": [desc(Product.is_featured), desc(Product.is_bestseller), asc(Product.id)],
        "price_asc": [asc(Product.price)],
        "price_desc": [desc(Product.price)],
        "rating": [desc(Product.rating), desc(Product.review_count)],
        "newest": [desc(Product.created_at), desc(Product.id)],
    }
    query = query.order_by(*sort_map.get(sort_by, sort_map["featured"]))

    total = query.count()
    total_pages = max(1, math.ceil(total / page_size))
    offset = (page - 1) * page_size
    items = query.offset(offset).limit(page_size).all()

    return ProductListResponse(
        items=[ProductResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{slug}", response_model=ProductResponse)
def get_product_by_slug(slug: str, db: Session = Depends(get_db)) -> ProductResponse:
    """Fetch full details for a single bouquet by slug."""
    product = (
        db.query(Product)
        .options(joinedload(Product.category))
        .filter(Product.slug == slug, Product.is_active.is_(True))
        .first()
    )
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bouquet not found.",
        )
    return ProductResponse.model_validate(product)


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> ProductResponse:
    """Create a new product (admin only)."""
    if db.query(Product).filter(or_(Product.slug == payload.slug, Product.sku == payload.sku)).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this slug or SKU already exists.",
        )
    if not db.get(Category, payload.category_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found.",
        )
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return ProductResponse.model_validate(product)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> ProductResponse:
    """Update product fields or stock inventory (admin only)."""
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return ProductResponse.model_validate(product)
