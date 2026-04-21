from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


class ProviderName(str, Enum):
    twilio = "twilio"
    meta = "meta"


class SendMessageRequest(BaseModel):
    provider: ProviderName
    recipient_phone: str = Field(..., description="E.164 formatted number, for example +15551234567")
    message: str = Field(..., min_length=1, description="Message body text")
    user_email: Optional[EmailStr] = Field(None, description="Optional email to associate with this recipient")


class SendMessageResponse(BaseModel):
    provider: ProviderName
    status: str
    provider_message_id: Optional[str]
    detail: str


class WebhookVerificationResponse(BaseModel):
    hub.challenge: str


class WebhookText(BaseModel):
    body: str


class WebhookMessage(BaseModel):
    from_: str = Field(..., alias="from")
    id: str
    text: Optional[WebhookText]
    type: Optional[str]


class WebhookContactProfile(BaseModel):
    name: Optional[str]


class WebhookContact(BaseModel):
    wa_id: str
    profile: Optional[WebhookContactProfile]


class WebhookValue(BaseModel):
    messaging_product: Optional[str]
    metadata: Optional[Dict[str, Any]]
    contacts: Optional[List[WebhookContact]]
    messages: Optional[List[WebhookMessage]]


class WebhookChange(BaseModel):
    field: str
    value: WebhookValue


class WebhookEntry(BaseModel):
    id: str
    changes: List[WebhookChange]


class IncomingWebhookPayload(BaseModel):
    object: str
    entry: List[WebhookEntry]
