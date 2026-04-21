from __future__ import annotations

from abc import ABC, abstractmethod


class MessagingService(ABC):
    @abstractmethod
    async def send_message(self, to: str, message: str) -> None:
        """Send a message to the specified recipient."""
        raise NotImplementedError
