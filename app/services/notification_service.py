from typing import Dict, Any
import logging

from app.services.messaging import MessagingService

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending notifications using different providers."""

    def __init__(self, provider: MessagingService):
        """
        Initialize notification service with a provider.

        Args:
            provider: MessagingService implementation (Twilio or Meta)
        """
        if not isinstance(provider, MessagingService):
            raise TypeError(f"Provider must implement MessagingService interface")
        self.provider = provider

    def send(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send a notification message.

        Args:
            to: Recipient identifier (phone number)
            message: Message content

        Returns:
            Response dict with status information
        """
        logger.info(f"Sending message via {self.provider.get_provider_name()} to {to}")
        result = self.provider.send_message(to, message)
        return result

    def change_provider(self, provider: MessagingService) -> None:
        """
        Switch to a different messaging provider.

        Args:
            provider: MessagingService implementation
        """
        if not isinstance(provider, MessagingService):
            raise TypeError(f"Provider must implement MessagingService interface")
        self.provider = provider
        logger.info(f"Switched to provider: {provider.get_provider_name()}")

    def get_current_provider(self) -> str:
        """Get the name of the current provider."""
        return self.provider.get_provider_name()
