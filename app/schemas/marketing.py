from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class NewsletterRequest(BaseModel):
    email: EmailStr


class NewsletterResponse(BaseModel):
    message: str
    email: EmailStr


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    email: EmailStr
    subject: str = Field(..., min_length=3, max_length=240)
    message: str = Field(..., min_length=10, max_length=3000)


class ContactResponse(BaseModel):
    id: int
    message: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
