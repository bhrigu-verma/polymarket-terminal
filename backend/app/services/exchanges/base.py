"""
Base exchange interface.
"""
from abc import ABC, abstractmethod
from typing import Optional


class BaseExchange(ABC):
    """Base class for exchange clients."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Exchange name."""
        pass

    @property
    @abstractmethod
    def fee_pct(self) -> float:
        """Exchange fee percentage."""
        pass

    @abstractmethod
    async def get_markets(self, limit: int = 100) -> list[dict]:
        """Get list of markets."""
        pass

    @abstractmethod
    async def get_market(self, market_id: str) -> Optional[dict]:
        """Get market details."""
        pass

    @abstractmethod
    async def get_orderbook(self, market_id: str) -> dict:
        """Get market orderbook."""
        pass

    @abstractmethod
    async def search_markets(self, query: str) -> list[dict]:
        """Search markets."""
        pass
