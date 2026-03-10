"""
Notification services for Telegram and Discord.
"""
import asyncio
from abc import ABC, abstractmethod
from typing import Optional

import httpx

from loguru import logger

from app.core.config import settings


class NotificationService(ABC):
    """Base class for notification services."""

    @abstractmethod
    async def send_alert(self, message: str, parse_mode: str = "HTML") -> bool:
        """Send an alert notification."""
        pass


class TelegramNotifier(NotificationService):
    """Telegram bot notification service."""

    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        self.bot_token = bot_token or settings.telegram_bot_token
        self.chat_id = chat_id or settings.telegram_chat_id
        self._client = httpx.AsyncClient(timeout=30.0)

    async def send_alert(self, message: str, parse_mode: str = "HTML") -> bool:
        """Send a Telegram message."""
        if not self.bot_token or not self.chat_id:
            logger.warning("Telegram not configured")
            return False

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"

        try:
            response = await self._client.post(
                url,
                json={
                    "chat_id": self.chat_id,
                    "text": message,
                    "parse_mode": parse_mode,
                    "disable_web_page_preview": True,
                }
            )

            if response.status_code == 200:
                logger.info("Telegram alert sent successfully")
                return True
            else:
                logger.error(f"Telegram API error: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
            return False

    async def send_price_alert(
        self,
        market_name: str,
        current_price: float,
        target_price: float,
        direction: str,
    ) -> bool:
        """Send a price alert."""
        emoji = "📈" if direction == "above" else "📉"
        message = (
            f"{emoji} <b>Price Alert</b>\n\n"
            f"<b>{market_name}</b>\n\n"
            f"Current: <code>{current_price:.2%}</code>\n"
            f"Target ({direction}): <code>{target_price:.2%}</code>\n\n"
            f"<i>Polymarket Terminal</i>"
        )
        return await self.send_alert(message)

    async def send_whale_alert(
        self,
        whale_name: str,
        market_name: str,
        action: str,
        amount: float,
    ) -> bool:
        """Send a whale activity alert."""
        emoji = "🐋" if action == "buy" else "📉"
        message = (
            f"{emoji} <b>Whale Alert</b>\n\n"
            f"<b>{whale_name}</b> {action.upper()} ${amount:,.0f}\n"
            f"Market: {market_name}\n\n"
            f"<i>Polymarket Terminal</i>"
        )
        return await self.send_alert(message)

    async def send_arbitrage_alert(
        self,
        market_name: str,
        profit_pct: float,
        potential_profit: float,
    ) -> bool:
        """Send an arbitrage opportunity alert."""
        message = (
            f"💰 <b>Arbitrage Opportunity</b>\n\n"
            f"<b>{market_name}</b>\n\n"
            f"Profit: <code>{profit_pct:.2f}%</code>\n"
            f"Potential: <code>${potential_profit:,.0f}</code>\n\n"
            f"<i>Polymarket Terminal</i>"
        )
        return await self.send_alert(message)

    async def close(self):
        """Close HTTP client."""
        await self._client.aclose()


class DiscordNotifier(NotificationService):
    """Discord webhook notification service."""

    def __init__(self, webhook_url: Optional[str] = None):
        self.webhook_url = webhook_url or settings.discord_webhook_url
        self._client = httpx.AsyncClient(timeout=30.0)

    async def send_alert(self, message: str, parse_mode: str = "HTML") -> bool:
        """Send a Discord webhook message."""
        if not self.webhook_url:
            logger.warning("Discord not configured")
            return False

        # Convert HTML to Discord markdown
        content = message.replace("<b>", "**").replace("</b>", "**")
        content = content.replace("<code>", "`").replace("</code>", "`")
        content = content.replace("<i>", "*").replace("</i>", "*")

        try:
            response = await self._client.post(
                self.webhook_url,
                json={"content": content}
            )

            if response.status_code in [200, 204]:
                logger.info("Discord alert sent successfully")
                return True
            else:
                logger.error(f"Discord webhook error: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Failed to send Discord alert: {e}")
            return False

    async def close(self):
        """Close HTTP client."""
        await self._client.aclose()


# Singleton instances
telegram_notifier = TelegramNotifier()
discord_notifier = DiscordNotifier()


async def send_notification(
    message: str,
    channels: list[str] = None,
) -> dict[str, bool]:
    """
    Send notification to multiple channels.

    Args:
        message: Message to send
        channels: List of channels ("telegram", "discord")

    Returns:
        Dict mapping channel to success status
    """
    if channels is None:
        channels = ["telegram"]  # Default to Telegram

    results = {}

    if "telegram" in channels:
        results["telegram"] = await telegram_notifier.send_alert(message)

    if "discord" in channels:
        results["discord"] = await discord_notifier.send_alert(message)

    return results
