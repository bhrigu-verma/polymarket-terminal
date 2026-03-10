"""
Polymarket exchange client.
"""
from typing import Optional

import httpx

from app.services.exchanges.base import BaseExchange


class PolymarketClient(BaseExchange):
    """Client for Polymarket API."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.base_url = "https://clob.polymarket.com"
        self._client = httpx.AsyncClient(timeout=30.0)

    @property
    def name(self) -> str:
        return "polymarket"

    @property
    def fee_pct(self) -> float:
        return 2.0

    async def get_markets(self, limit: int = 100) -> list[dict]:
        """Get list of markets from Polymarket."""
        # Try Gamma API first (more reliable for market discovery)
        try:
            response = await self._client.get(
                "https://gamma-api.polymarket.com/markets",
                params={
                    "limit": limit,
                    "active": True,
                    "closed": False,
                    "order": "volume24hr",
                    "ascending": False,
                }
            )
            if response.status_code == 200:
                data = response.json()
                # Gamma API returns a flat list
                if isinstance(data, list):
                    return self._normalize_markets(data)
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"Gamma API error: {e}")

        # Fallback to CLOB API
        try:
            response = await self._client.get(
                f"{self.base_url}/markets",
                params={"limit": limit, "active": True}
            )
            if response.status_code == 200:
                data = response.json()
                # CLOB API wraps in {"data": [...]}
                markets = data.get("data", data) if isinstance(data, dict) else data
                return self._normalize_markets(markets)
        except Exception:
            pass

        return []

    async def get_market(self, market_id: str) -> Optional[dict]:
        """Get market details from Polymarket."""
        try:
            response = await self._client.get(
                f"{self.base_url}/markets/{market_id}"
            )
            if response.status_code == 200:
                data = response.json()
                return self._normalize_market(data)
        except Exception:
            pass

        # Try Gamma API
        try:
            response = await self._client.get(
                f"https://gamma-api.polymarket.com/markets/{market_id}"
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
            response = await self._client.get(
                f"{self.base_url}/book",
                params={"token_id": market_id}
            )
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass

        return {"bids": [], "asks": []}

    async def search_markets(self, query: str) -> list[dict]:
        """Search markets on Polymarket."""
        try:
            response = await self._client.get(
                "https://gamma-api.polymarket.com/markets",
                params={"question": query, "limit": 20}
            )
            if response.status_code == 200:
                return self._normalize_markets(response.json())
        except Exception:
            pass

        return []

    async def get_market_trades(self, market_id: str, limit: int = 50) -> list[dict]:
        """Get recent trades for a market."""
        try:
            response = await self._client.get(
                f"{self.base_url}/trades",
                params={"token_id": market_id, "limit": limit}
            )
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass

        return []

    async def close(self):
        """Close the HTTP client."""
        await self._client.aclose()

    def _normalize_markets(self, markets: list[dict]) -> list[dict]:
        """Normalize market data from Polymarket API."""
        normalized = []
        for market in markets:
            try:
                normalized.append(self._normalize_market(market))
            except Exception:
                continue
        return normalized

    def _normalize_market(self, market: dict) -> dict:
        """Normalize a single market."""
        # Get current prices
        outcomes = market.get("outcomes", [])
        prices = market.get("outcomePrices", [])

        # Handle string outcomes (could be JSON string or list)
        if isinstance(outcomes, str):
            try:
                import json
                outcomes = json.loads(outcomes)
            except Exception:
                outcomes = []
        if isinstance(prices, str):
            try:
                import json
                prices = json.loads(prices)
            except Exception:
                prices = []

        yes_price = None
        no_price = None

        if "Yes" in outcomes:
            idx = outcomes.index("Yes")
            if idx < len(prices):
                try:
                    val = str(prices[idx]).strip("%")
                    yes_price = float(val)
                except (ValueError, TypeError):
                    pass

        if "No" in outcomes:
            idx = outcomes.index("No")
            if idx < len(prices):
                try:
                    val = str(prices[idx]).strip("%")
                    no_price = float(val)
                except (ValueError, TypeError):
                    pass

        return {
            "id": market.get("conditionId") or market.get("id"),
            "platform": "polymarket",
            "question": market.get("question", ""),
            "description": market.get("description", ""),
            # Prices from Gamma API are already 0-1 (e.g. 0.72)
            # Prices from CLOB API are also 0-1
            # Only divide by 100 if > 1 (i.e. percentage format)
            "yes_price": (yes_price / 100 if yes_price and yes_price > 1 else yes_price),
            "no_price": (no_price / 100 if no_price and no_price > 1 else no_price),
            "volume_24h": float(market.get("volume24hr", 0)),
            "volume_total": float(market.get("volume", 0)),
            "liquidity": float(market.get("liquidity", 0)),
            "category": market.get("category", ""),
            "status": market.get("active", True) and "active" or "closed",
            "end_date": market.get("endDate"),
            "image_url": market.get("image"),
        }


# Singleton instance
polymarket_client = PolymarketClient()
