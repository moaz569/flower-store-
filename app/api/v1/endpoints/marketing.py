from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.marketing import ContactMessage, NewsletterSubscriber
from app.schemas.marketing import (
    ContactRequest,
    ContactResponse,
    NewsletterRequest,
    NewsletterResponse,
)

router = APIRouter(tags=["Marketing"])


@router.post("/newsletter/subscribe", response_model=NewsletterResponse, status_code=status.HTTP_201_CREATED)
def subscribe_newsletter(payload: NewsletterRequest, db: Session = Depends(get_db)) -> NewsletterResponse:
    """Subscribe an email address to seasonal floral notes and exclusive offers."""
    email = payload.email.lower()
    existing = db.query(NewsletterSubscriber).filter(NewsletterSubscriber.email == email).first()
    if existing:
        return NewsletterResponse(
            message="You are already part of the Aurelia Florals inner circle. Enjoy code BLOOM15 on your next order.",
            email=email,
        )

    db.add(NewsletterSubscriber(email=email))
    db.commit()
    return NewsletterResponse(
        message="Welcome to Aurelia Florals. Use code BLOOM15 for 15% off your next bouquet.",
        email=email,
    )


@router.post("/contact", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
def submit_contact_message(payload: ContactRequest, db: Session = Depends(get_db)) -> ContactResponse:
    """Persist a customer inquiry submitted via the Contact Us page."""
    msg = ContactMessage(
        name=payload.name.strip(),
        email=payload.email.lower(),
        subject=payload.subject.strip(),
        message=payload.message.strip(),
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return ContactResponse(
        id=msg.id,
        message="Thank you for reaching out. Our floral concierge will reply within 24 hours.",
        created_at=msg.created_at,
    )
