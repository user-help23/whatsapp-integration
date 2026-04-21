from abc import ABC, abstractmethod
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class MessagingService(ABC):
    """Abstract base class for messaging providers."""

    @abstractmethod
    def send_message(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send a message to a recipient.

        Args:
            to: Recipient identifier (phone number)
            message: Message content

        Returns:
            Dict with keys:
                - success: bool
                - message_id: str (if success)
                - error: str (if failed)
                - provider: str
                - timestamp: str
        """
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        """Return the name of the messaging provider."""
        pass
