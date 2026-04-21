from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import Dict, Any
import logging
from datetime import datetime

from app.services.notification_service import NotificationService
from app.services.providers import TwilioProvider, MetaWhatsAppProvider
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["messaging"])


class SendMessageRequest(BaseModel):
    """Request model for sending messages."""
    to: str = Field(..., description="Recipient phone number")
    message: str = Field(..., description="Message content")
    provider: str = Field(default=settings.DEFAULT_PROVIDER, description="Provider to use (twilio or meta)")


class SendMessageResponse(BaseModel):
    """Response model for message sending."""
    success: bool
    message_id: str = None
    error: str = None
    provider: str
    timestamp: str


class WebhookMessageRequest(BaseModel):
    """Request model for incoming webhook messages."""
    object: str
    entry: list


def get_notification_service(provider_name: str = settings.DEFAULT_PROVIDER) -> NotificationService:
    """Dependency to get notification service with specified provider."""
    try:
        if provider_name.lower() == "twilio":
            provider = TwilioProvider()
        elif provider_name.lower() == "meta":
            provider = MetaWhatsAppProvider()
        else:
            raise ValueError(f"Unknown provider: {provider_name}")

        return NotificationService(provider)
    except Exception as e:
        logger.error(f"Failed to initialize notification service: {str(e)}")
        raise


@router.post("/send", response_model=SendMessageResponse)
async def send_message(request: SendMessageRequest) -> Dict[str, Any]:
    """
    Send a WhatsApp message.

    - **to**: Recipient phone number (format: +1234567890 or 1234567890)
    - **message**: Message content
    - **provider**: Messaging provider (twilio or meta)
    """
    try:
        service = get_notification_service(request.provider)
        result = service.send(request.to, request.message)

        if result.get("success"):
            logger.info(f"Message successfully sent to {request.to} via {request.provider}")
            return SendMessageResponse(
                success=True,
                message_id=result.get("message_id"),
                provider=result.get("provider"),
                timestamp=result.get("timestamp")
            )
        else:
            logger.warning(f"Failed to send message to {request.to}: {result.get('error')}")
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to send message")
            )

    except ValueError as e:
        logger.error(f"Configuration error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(...),
    hub_challenge: str = Query(...),
    hub_verify_token: str = Query(...)
) -> Dict[str, Any]:
    """
    Verify Meta webhook subscription.

    - **hub_mode**: Webhook mode (should be "subscribe")
    - **hub_challenge**: Challenge string from Meta
    - **hub_verify_token**: Verification token
    """
    if hub_verify_token != settings.META_WEBHOOK_VERIFY_TOKEN:
        logger.warning("Invalid webhook verification token")
        raise HTTPException(status_code=403, detail="Invalid token")

    if hub_mode != "subscribe":
        logger.warning(f"Invalid hub mode: {hub_mode}")
        raise HTTPException(status_code=400, detail="Invalid mode")

    logger.info("Webhook verified successfully")
    return {"challenge": hub_challenge}


@router.post("/webhook")
async def receive_webhook(request: WebhookMessageRequest) -> Dict[str, str]:
    """
    Receive incoming messages from Meta WhatsApp webhook.

    - **object**: Event object type
    - **entry**: List of webhook entries
    """
    try:
        logger.debug(f"Received webhook: {request.object}")

        if request.object != "whatsapp_business_account":
            logger.warning(f"Unexpected object type: {request.object}")
            return {"status": "ignored"}

        for entry in request.entry:
            changes = entry.get("changes", [])
            for change in changes:
                value = change.get("value", {})
                messages = value.get("messages", [])

                for msg in messages:
                    from_phone = msg.get("from")
                    message_type = msg.get("type", "text")
                    timestamp = msg.get("timestamp")

                    if message_type == "text":
                        text = msg.get("text", {}).get("body", "")
                        logger.info(f"Received text message from {from_phone}: {text}")
                    else:
                        logger.info(f"Received {message_type} message from {from_phone}")

        return {"status": "received"}

    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        return {"status": "error"}


@router.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}
