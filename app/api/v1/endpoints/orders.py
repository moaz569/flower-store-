from datetime import datetime, timezone
import secrets
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_cart_session_id, get_current_user, get_optional_user
from app.db.session import get_db
from app.models.cart import Cart, CartItem
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.user import User
from app.schemas.order import OrderCreate, OrderResponse
from app.services.pricing import compute_customized_unit_price, compute_order_totals

router = APIRouter(prefix="/orders", tags=["Orders"])


def _generate_order_number() -> str:
    date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
    token = secrets.token_hex(2).upper()
    return f"AUR-{date_part}-{token}"


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    session_id: str = Depends(get_cart_session_id),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> OrderResponse:
    """Create a floral order, validate inventory, compute totals, and clear session cart."""
    cart = (
        db.query(Cart)
        .options(joinedload(Cart.items).joinedload(CartItem.product))
        .filter(Cart.session_id == session_id)
        .first()
    )

    requested_items: list[tuple[Product, int, float, dict]] = []

    if payload.items:
        for req_item in payload.items:
            product = db.get(Product, req_item.product_id)
            if not product or not product.is_active:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Product ID {req_item.product_id} not found.",
                )
            unit_price = compute_customized_unit_price(product.price, req_item.customization)
            requested_items.append((product, req_item.quantity, unit_price, req_item.customization))
    elif cart and cart.items:
        for cart_item in cart.items:
            if not cart_item.product:
                continue
            requested_items.append(
                (cart_item.product, cart_item.quantity, cart_item.unit_price, cart_item.customization or {})
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot place an order with an empty cart.",
        )

    for product, qty, _, _ in requested_items:
        if product.stock_quantity < qty:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient inventory for '{product.name}'. Available: {product.stock_quantity}.",
            )

    subtotal = round(sum(unit_price * qty for _, qty, unit_price, _ in requested_items), 2)
    promo_input = payload.promo_code or (cart.promo_code if cart else None)
    discount_amount, shipping_cost, total_amount, applied_code = compute_order_totals(
        subtotal, promo_input, db
    )

    order = Order(
        order_number=_generate_order_number(),
        user_id=user.id if user else None,
        customer_name=payload.customer_name.strip(),
        customer_email=payload.customer_email.lower(),
        customer_phone=payload.customer_phone.strip(),
        shipping_address=payload.shipping_address.model_dump(),
        delivery_date=payload.delivery_date,
        delivery_window=payload.delivery_window,
        gift_note=payload.gift_note.strip() if payload.gift_note else None,
        subtotal=subtotal,
        discount_amount=discount_amount,
        shipping_cost=shipping_cost,
        total_amount=total_amount,
        promo_code=applied_code,
        status="confirmed",
        payment_status="paid" if payload.payment_intent_id else "pending",
        payment_intent_id=payload.payment_intent_id,
    )
    db.add(order)
    db.flush()

    for product, qty, unit_price, customization in requested_items:
        product.stock_quantity -= qty
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                product_image=product.image_url,
                quantity=qty,
                unit_price=unit_price,
                customization=customization,
            )
        )

    if cart:
        for item in list(cart.items):
            db.delete(item)
        cart.promo_code = None

    db.commit()
    db.refresh(order)
    return OrderResponse.model_validate(order)


@router.get("/my-orders", response_model=List[OrderResponse])
def list_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[OrderResponse]:
    """List order history for the authenticated customer."""
    orders = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return [OrderResponse.model_validate(order) for order in orders]


@router.get("/{order_number}", response_model=OrderResponse)
def get_order_by_number(order_number: str, db: Session = Depends(get_db)) -> OrderResponse:
    """Retrieve order confirmation details by order number."""
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.order_number == order_number.strip().upper())
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    return OrderResponse.model_validate(order)
