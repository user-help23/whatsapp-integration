from typing import Dict, Any
import logging
from datetime import datetime
import requests

from app.services.messaging import MessagingService
from app.core.config import settings

logger = logging.getLogger(__name__)


class MetaWhatsAppProvider(MessagingService):
    """Meta WhatsApp Business API messaging provider."""

    def __init__(self):
        """Initialize Meta WhatsApp provider."""
        self.business_phone_id = settings.META_BUSINESS_PHONE_ID
        self.access_token = settings.META_ACCESS_TOKEN
        self.api_version = settings.META_API_VERSION

        if not all([self.business_phone_id, self.access_token]):
            raise ValueError("Missing Meta credentials in environment variables")

        self.base_url = f"https://graph.instagram.com/{self.api_version}"

    def send_message(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send WhatsApp message via Meta Graph API.

        Args:
            to: Phone number (format: +1234567890 or without +)
            message: Message content

        Returns:
            Response dict with status and message ID or error
        """
        try:
            if not to.startswith("+"):
                to = f"+{to}"

            # Remove all non-digit characters except +
            to_clean = "".join(c for c in to if c.isdigit() or c == "+")

            url = f"{self.base_url}/{self.business_phone_id}/messages"
            
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            payload = {
                "messaging_product": "whatsapp",
                "to": to_clean,
                "type": "text",
                "text": {
                    "body": message
                }
            }

            response = requests.post(url, json=payload, headers=headers, timeout=10)

            if response.status_code in [200, 201]:
                data = response.json()
                message_id = data.get("messages", [{}])[0].get("id", "unknown")
                logger.info(f"Message sent via Meta. ID: {message_id}")
                return {
                    "success": True,
                    "message_id": message_id,
                    "provider": "meta",
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                error_msg = response.json().get("error", {}).get("message", "Unknown error")
                logger.error(f"Meta API error: {error_msg}")
                return {
                    "success": False,
                    "error": f"Meta API error: {error_msg}",
                    "provider": "meta",
                    "timestamp": datetime.utcnow().isoformat()
                }

        except requests.exceptions.Timeout:
            logger.error("Meta API request timeout")
            return {
                "success": False,
                "error": "Request timeout",
                "provider": "meta",
                "timestamp": datetime.utcnow().isoformat()
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Meta API request error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "provider": "meta",
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Unexpected error sending message via Meta: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "provider": "meta",
                "timestamp": datetime.utcnow().isoformat()
            }

    def get_provider_name(self) -> str:
        """Return provider name."""
        return "meta"
