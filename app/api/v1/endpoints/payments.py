import secrets

from fastapi import APIRouter, HTTPException, Request, status
import stripe

from app.core.config import get_settings
from app.schemas.payment import CreatePaymentIntentRequest, CreatePaymentIntentResponse

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/create-intent", response_model=CreatePaymentIntentResponse)
def create_payment_intent(payload: CreatePaymentIntentRequest) -> CreatePaymentIntentResponse:
    """Create a Stripe PaymentIntent when configured, or a sandbox payment intent for local checkout."""
    settings = get_settings()
    amount_cents = max(50, int(round(payload.amount * 100)))

    if settings.STRIPE_SECRET_KEY:
        stripe.api_key = settings.STRIPE_SECRET_KEY
        try:
            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency=payload.currency.lower(),
                receipt_email=payload.customer_email,
                automatic_payment_methods={"enabled": True},
            )
            return CreatePaymentIntentResponse(
                payment_intent_id=intent.id,
                client_secret=intent.client_secret,
                mode="stripe",
                amount_cents=amount_cents,
                currency=payload.currency.lower(),
            )
        except stripe.StripeError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Payment gateway error: {str(exc)}",
            ) from exc

    sandbox_id = f"pi_sandbox_{secrets.token_hex(8)}"
    return CreatePaymentIntentResponse(
        payment_intent_id=sandbox_id,
        client_secret=f"{sandbox_id}_secret_{secrets.token_hex(12)}",
        mode="sandbox",
        amount_cents=amount_cents,
        currency=payload.currency.lower(),
    )


@router.post("/webhook")
async def stripe_webhook(request: Request) -> dict[str, str]:
    """Handle Stripe webhook events with signature verification when configured."""
    settings = get_settings()
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    if settings.STRIPE_WEBHOOK_SECRET and settings.STRIPE_SECRET_KEY:
        try:
            stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid payload") from exc
        except stripe.SignatureVerificationError as exc:
            raise HTTPException(status_code=400, detail="Invalid signature") from exc

    return {"status": "received"}
