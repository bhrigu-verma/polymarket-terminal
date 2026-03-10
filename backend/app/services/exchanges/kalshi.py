"""
Kalshi exchange client.
"""
from typing import Optional

import httpx

from app.services.exchanges.base import BaseExchange


class KalshiClient(BaseExchange):
    """Client for Kalshi API."""

    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = "https://api.elections.kalshi.com/trade-api/v2"
        self._client = httpx.AsyncClient(timeout=30.0)

    @property
    def name(self) -> str:
        return "kalshi"

    @property
    def fee_pct(self) -> float:
        return 0.0

    async def get_markets(self, limit: int = 100) -> list[dict]:
        """Get list of markets from Kalshi."""
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            response = await self._client.get(
                f"{self.base_url}/markets",
                params={"limit": limit, "status": "active"},
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                return self._normalize_markets(data.get("markets", []))
        except Exception:
            pass

        return []

    async def get_market(self, market_id: str) -> Optional[dict]:
        """Get market details from Kalshi."""
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            response = await self._client.get(
                f"{self.base_url}/markets/{market_id}",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                return self._normalize_market(data)
        except Exception:
            pass

        return None

    async def get_orderbook(self, market_id: str) -> dict:
        """Get orderbook for a market."""
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            response = await self._client.get(
                f"{self.base_url}/markets/{market_id}/orderbook",
                headers=headers
            )
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass

        return {"bids": [], "asks": []}

    async def search_markets(self, query: str) -> list[dict]:
        """Search markets on Kalshi."""
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            response = await self._client.get(
                f"{self.base_url}/markets",
                params={"ticker_search": query, "limit": 20},
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                return self._normalize_markets(data.get("markets", []))
        except Exception:
            pass

        return []

    async def close(self):
        """Close the HTTP client."""
        await self._client.aclose()

    def _normalize_markets(self, markets: list[dict]) -> list[dict]:
        """Normalize market data from Kalshi API."""
        normalized = []
        for market in markets:
            try:
                normalized.append(self._normalize_market(market))
            except Exception:
                continue
        return normalized

    def _normalize_market(self, market: dict) -> dict:
        """Normalize a single market."""
        # Get current price
        yes_price = None
        no_price = None

        if "yes_bid" in market:
            yes_price = market.get("yes_bid", 0)
        if "no_bid" in market:
            no_price = market.get("no_bid", 0)

        return {
            "id": market.get("ticker") or market.get("market_ticker"),
            "platform": "kalshi",
            "question": market.get("title") or market.get("question", ""),
            "description": market.get("description", ""),
            "yes_price": float(yes_price) if yes_price else None,
            "no_price": float(no_price) if no_price else None,
            "volume_24h": float(market.get("volume_24h", 0)),
            "volume_total": float(market.get("volume", 0)),
            "liquidity": float(market.get("liquidity", 0)),
            "category": market.get("category", ""),
            "status": market.get("status", "active"),
            "end_date": market.get("close_time"),
            "image_url": None,
        }


# Singleton instance
kalshi_client = KalshiClient()
