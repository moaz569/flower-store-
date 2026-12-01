from typing import Optional

from pydantic import BaseModel, Field


class CreatePaymentIntentRequest(BaseModel):
    amount: float = Field(..., gt=0)
    currency: str = Field(default="usd", min_length=3, max_length=3)
    customer_email: Optional[str] = None


class CreatePaymentIntentResponse(BaseModel):
    payment_intent_id: str
    client_secret: str
    mode: str
    amount_cents: int
    currency: str
