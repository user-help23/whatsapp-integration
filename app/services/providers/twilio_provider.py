from typing import Dict, Any
import logging
from datetime import datetime
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

from app.services.messaging import MessagingService
from app.core.config import settings

logger = logging.getLogger(__name__)


class TwilioProvider(MessagingService):
    """Twilio WhatsApp messaging provider."""

    def __init__(self):
        """Initialize Twilio client."""
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.phone_number = settings.TWILIO_PHONE_NUMBER
        
        if not all([self.account_sid, self.auth_token, self.phone_number]):
            raise ValueError("Missing Twilio credentials in environment variables")
        
        self.client = Client(self.account_sid, self.auth_token)

    def send_message(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send WhatsApp message via Twilio.

        Args:
            to: Phone number (format: +1234567890)
            message: Message content

        Returns:
            Response dict with status and message ID or error
        """
        try:
            if not to.startswith("+"):
                to = f"+{to}"

            msg = self.client.messages.create(
                from_=f"whatsapp:{self.phone_number}",
                to=f"whatsapp:{to}",
                body=message
            )

            logger.info(f"Message sent via Twilio. SID: {msg.sid}")
            return {
                "success": True,
                "message_id": msg.sid,
                "provider": "twilio",
                "timestamp": datetime.utcnow().isoformat()
            }

        except TwilioRestException as e:
            logger.error(f"Twilio error: {e.msg} (Code: {e.code})")
            return {
                "success": False,
                "error": f"Twilio error: {e.msg}",
                "provider": "twilio",
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Unexpected error sending message via Twilio: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "provider": "twilio",
                "timestamp": datetime.utcnow().isoformat()
            }

    def get_provider_name(self) -> str:
        """Return provider name."""
        return "twilio"
