"""Shared pricing and cart calculation helpers."""

from typing import Any, Optional

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.marketing import PromoCode

SIZE_MULTIPLIERS: dict[str, float] = {
    "Classic": 1.0,
    "Deluxe": 1.35,
    "Grand": 1.7,
}

VASE_SURCHARGE: float = 28.0


def compute_customized_unit_price(base_price: float, customization: Optional[dict[str, Any]]) -> float:
    """Compute final unit price from base product price and bouquet customization."""
    opts = customization or {}
    size = str(opts.get("size", "Classic"))
    multiplier = SIZE_MULTIPLIERS.get(size, 1.0)
    vase_add = VASE_SURCHARGE if opts.get("include_vase") else 0.0
    return round((base_price * multiplier) + vase_add, 2)


def compute_order_totals(
    subtotal: float,
    promo_code: Optional[str],
    db: Session,
) -> tuple[float, float, float, Optional[str]]:
    """Compute (discount_amount, shipping_cost, total, validated_promo_code)."""
    settings = get_settings()
    discount_amount = 0.0
    applied_code: Optional[str] = None

    if promo_code:
        normalized = promo_code.strip().upper()
        promo = (
            db.query(PromoCode)
            .filter(PromoCode.code == normalized, PromoCode.is_active.is_(True))
            .first()
        )
        if promo and subtotal >= promo.min_order_amount:
            discount_amount = round(subtotal * (promo.discount_percent / 100.0), 2)
            applied_code = promo.code

    discounted_subtotal = max(0.0, subtotal - discount_amount)
    shipping_cost = (
        0.0
        if subtotal == 0 or discounted_subtotal >= settings.FREE_SHIPPING_THRESHOLD
        else settings.STANDARD_SHIPPING_FEE
    )
    total = round(discounted_subtotal + shipping_cost, 2)
    return discount_amount, shipping_cost, total, applied_code
