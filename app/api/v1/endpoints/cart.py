from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_cart_session_id, get_optional_user
from app.core.config import get_settings
from app.db.session import get_db
from app.models.cart import Cart, CartItem
from app.models.marketing import PromoCode
from app.models.product import Product
from app.models.user import User
from app.schemas.cart import (
    ApplyPromoRequest,
    BouquetCustomization,
    CartItemCreate,
    CartItemProductSummary,
    CartItemResponse,
    CartResponse,
    CartItemUpdate,
)
from app.services.pricing import compute_customized_unit_price, compute_order_totals

router = APIRouter(prefix="/cart", tags=["Cart"])


def _get_or_create_cart(session_id: str, user: Optional[User], db: Session) -> Cart:
    cart = (
        db.query(Cart)
        .options(joinedload(Cart.items).joinedload(CartItem.product))
        .filter(Cart.session_id == session_id)
        .first()
    )
    if not cart:
        cart = Cart(session_id=session_id, user_id=user.id if user else None)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    elif user and not cart.user_id:
        cart.user_id = user.id
        db.commit()
        db.refresh(cart)
    return cart


def _serialize_cart(cart: Cart, db: Session) -> CartResponse:
    settings = get_settings()
    items_out: list[CartItemResponse] = []
    subtotal = 0.0
    item_count = 0

    for item in cart.items:
        if not item.product:
            continue
        line_total = round(item.unit_price * item.quantity, 2)
        subtotal += line_total
        item_count += item.quantity
        items_out.append(
            CartItemResponse(
                id=item.id,
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.unit_price,
                line_total=line_total,
                customization=BouquetCustomization(**(item.customization or {})),
                product=CartItemProductSummary.model_validate(item.product),
            )
        )

    subtotal = round(subtotal, 2)
    discount_amount, shipping_cost, total, applied_code = compute_order_totals(
        subtotal, cart.promo_code, db
    )

    return CartResponse(
        session_id=cart.session_id,
        items=items_out,
        item_count=item_count,
        subtotal=subtotal,
        discount_amount=discount_amount,
        shipping_cost=shipping_cost,
        free_shipping_threshold=settings.FREE_SHIPPING_THRESHOLD,
        total=total,
        promo_code=applied_code,
    )


@router.get("", response_model=CartResponse)
def get_cart(
    session_id: str = Depends(get_cart_session_id),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    """Retrieve the active shopping cart for the session."""
    cart = _get_or_create_cart(session_id, user, db)
    return _serialize_cart(cart, db)


@router.post("/items", response_model=CartResponse, status_code=status.HTTP_201_CREATED)
def add_cart_item(
    payload: CartItemCreate,
    session_id: str = Depends(get_cart_session_id),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    """Add a bouquet with optional customizations to the cart."""
    product = db.get(Product, payload.product_id)
    if not product or not product.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bouquet not found.")
    if product.stock_quantity < payload.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Only {product.stock_quantity} stems/arrangements currently in stock.",
        )

    cart = _get_or_create_cart(session_id, user, db)
    customization_dict = payload.customization.model_dump()
    unit_price = compute_customized_unit_price(product.price, customization_dict)

    existing_item = next(
        (
            item
            for item in cart.items
            if item.product_id == payload.product_id and item.customization == customization_dict
        ),
        None,
    )

    if existing_item:
        new_qty = existing_item.quantity + payload.quantity
        if new_qty > product.stock_quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {product.stock_quantity} available in stock.",
            )
        existing_item.quantity = new_qty
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product.id,
            quantity=payload.quantity,
            unit_price=unit_price,
            customization=customization_dict,
        )
        db.add(cart_item)

    db.commit()
    db.expire_all()
    cart = _get_or_create_cart(session_id, user, db)
    return _serialize_cart(cart, db)


@router.patch("/items/{item_id}", response_model=CartResponse)
def update_cart_item(
    item_id: int,
    payload: CartItemUpdate,
    session_id: str = Depends(get_cart_session_id),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    """Update quantity of a cart line item, or remove if quantity is 0."""
    cart = _get_or_create_cart(session_id, user, db)
    item = next((i for i in cart.items if i.id == item_id), None)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")

    if payload.quantity == 0:
        db.delete(item)
    else:
        if item.product and payload.quantity > item.product.stock_quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {item.product.stock_quantity} available in stock.",
            )
        item.quantity = payload.quantity

    db.commit()
    db.expire_all()
    cart = _get_or_create_cart(session_id, user, db)
    return _serialize_cart(cart, db)


@router.delete("/items/{item_id}", response_model=CartResponse)
def remove_cart_item(
    item_id: int,
    session_id: str = Depends(get_cart_session_id),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    """Remove an item from the cart."""
    cart = _get_or_create_cart(session_id, user, db)
    item = next((i for i in cart.items if i.id == item_id), None)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found.")
    db.delete(item)
    db.commit()
    db.expire_all()
    cart = _get_or_create_cart(session_id, user, db)
    return _serialize_cart(cart, db)


@router.post("/promo", response_model=CartResponse)
def apply_promo_code(
    payload: ApplyPromoRequest,
    session_id: str = Depends(get_cart_session_id),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    """Validate and apply a promotional code to the active cart."""
    cart = _get_or_create_cart(session_id, user, db)
    code = payload.code.strip().upper()
    promo = db.query(PromoCode).filter(PromoCode.code == code, PromoCode.is_active.is_(True)).first()
    if not promo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid or expired promo code.")

    subtotal = sum(item.unit_price * item.quantity for item in cart.items)
    if subtotal < promo.min_order_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum order of \${promo.min_order_amount:.2f} required for code {promo.code}.",
        )

    cart.promo_code = promo.code
    db.commit()
    db.expire_all()
    cart = _get_or_create_cart(session_id, user, db)
    return _serialize_cart(cart, db)


@router.delete("", response_model=CartResponse)
def clear_cart(
    session_id: str = Depends(get_cart_session_id),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> CartResponse:
    """Clear all items and promo code from the active cart."""
    cart = _get_or_create_cart(session_id, user, db)
    for item in list(cart.items):
        db.delete(item)
    cart.promo_code = None
    db.commit()
    db.expire_all()
    cart = _get_or_create_cart(session_id, user, db)
    return _serialize_cart(cart, db)
