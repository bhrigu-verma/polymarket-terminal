"""
Whale Intelligence System
Tracks large holders, clusters wallets, and generates copy-trade signals.

Data Sources:
1. Polymarket Data API: /holders endpoint
2. Gamma API: top-level market data
"""
import httpx
from typing import List, Dict, Any, Optional
from loguru import logger
from datetime import datetime


class WhaleTracker:
    """
    Tracks whale wallets and generates intelligence signals.
    """

    def __init__(self, whale_threshold: float = 50_000):
        self.whale_threshold = whale_threshold  # $50K+ = whale
        self._client = httpx.AsyncClient(timeout=30.0)
        self.whale_data: Dict[str, Dict[str, Any]] = {}  # address -> data
        self.recent_activity: List[Dict[str, Any]] = []
        self.last_scan_time: str = ""

        # Known entities (from public data)
        self.known_entities: Dict[str, Dict[str, str]] = {
            # These would come from Arkham/Dune in production
        }

    async def fetch_top_holders(self, condition_id: str) -> List[Dict[str, Any]]:
        """
        Fetch top holders for a market from the Polymarket Data API.
        
        Response format: [{token, holders: [{proxyWallet, amount, outcomeIndex, name, ...}]}]
        """
        url = "https://data-api.polymarket.com/holders"
        try:
            response = await self._client.get(
                url,
                params={"market": condition_id}
            )
            if response.status_code == 200:
                data = response.json()
                # API returns list of token groups, each with holders
                all_holders = []
                if isinstance(data, list):
                    for token_group in data:
                        holders = token_group.get("holders", [])
                        for h in holders:
                            h["_outcome_index"] = token_group.get("outcomeIndex", h.get("outcomeIndex", 0))
                        all_holders.extend(holders)
                logger.debug(f"Fetched {len(all_holders)} holders for market {condition_id[:16]}...")
                return all_holders
            else:
                logger.debug(f"Holders API returned {response.status_code} for {condition_id[:16]}")
                return []
        except Exception as e:
            logger.warning(f"Error fetching holders: {e}")
            return []

    async def scan_market_whales(self, market: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Scan a single market for whale positions.
        """
        condition_id = market.get("id", "")
        if not condition_id:
            return []

        holders = await self.fetch_top_holders(condition_id)
        whales = []

        for holder in holders:
            # Parse real Polymarket holder format
            address = holder.get("proxyWallet") or holder.get("address") or ""
            position = holder.get("amount") or holder.get("value") or 0
            name = holder.get("name") or holder.get("pseudonym") or address[:10]
            outcome_index = holder.get("_outcome_index", holder.get("outcomeIndex", 0))
            side = "Yes" if outcome_index == 0 else "No"

            try:
                position = float(position)
            except (ValueError, TypeError):
                continue

            if position >= self.whale_threshold:
                whale_info = {
                    "address": address,
                    "name": name,
                    "position_value": position,
                    "market_id": condition_id,
                    "market_question": market.get("question", ""),
                    "side": side,
                    "detected_at": datetime.utcnow().isoformat(),
                    "entity": self.known_entities.get(address, None),
                }
                whales.append(whale_info)

                # Update whale database
                if address not in self.whale_data:
                    self.whale_data[address] = {
                        "address": address,
                        "name": name,
                        "first_seen": datetime.utcnow().isoformat(),
                        "total_volume": 0,
                        "markets": [],
                        "entity": self.known_entities.get(address, None),
                    }
                self.whale_data[address]["total_volume"] += position
                if condition_id not in self.whale_data[address]["markets"]:
                    self.whale_data[address]["markets"].append(condition_id)

        return whales

    async def scan_all_markets(self, markets: List[Dict[str, Any]], top_n: int = 10) -> Dict[str, Any]:
        """
        Scan top N markets (by volume) for whale activity.
        """
        self.last_scan_time = datetime.utcnow().isoformat()
        self.recent_activity = []

        # Sort by volume and take top N
        sorted_markets = sorted(
            markets, key=lambda m: m.get("volume_24h", 0), reverse=True
        )[:top_n]

        total_whales_found = 0
        for market in sorted_markets:
            try:
                whales = await self.scan_market_whales(market)
                self.recent_activity.extend(whales)
                total_whales_found += len(whales)
            except Exception as e:
                logger.warning(f"Error scanning market {market.get('question', '')[:40]}: {e}")

        self.recent_activity.sort(
            key=lambda w: w.get("position_value", 0), reverse=True
        )

        logger.info(f"Whale scan complete: found {total_whales_found} whale positions across {len(sorted_markets)} markets")

        return {
            "whales_found": total_whales_found,
            "unique_addresses": len(set(w["address"] for w in self.recent_activity)),
            "markets_scanned": len(sorted_markets),
            "last_scan": self.last_scan_time,
        }

    def generate_signals(self) -> List[Dict[str, Any]]:
        """
        Generate copy-trade signals based on whale activity.
        """
        signals = []

        # Group by market
        markets: Dict[str, List[Dict[str, Any]]] = {}
        for activity in self.recent_activity:
            mid = activity["market_id"]
            if mid not in markets:
                markets[mid] = []
            markets[mid].append(activity)

        for market_id, whales in markets.items():
            total_yes = sum(
                w["position_value"]
                for w in whales
                if w.get("side", "").lower() in ("yes", "long")
            )
            total_no = sum(
                w["position_value"]
                for w in whales
                if w.get("side", "").lower() in ("no", "short")
            )
            total_whale_volume = total_yes + total_no

            if total_whale_volume == 0:
                continue

            # Signal: majority whale direction
            if total_yes > total_no * 1.5:
                direction = "BUY_YES"
                confidence = min(95, int((total_yes / total_whale_volume) * 100))
            elif total_no > total_yes * 1.5:
                direction = "BUY_NO"
                confidence = min(95, int((total_no / total_whale_volume) * 100))
            else:
                direction = "NEUTRAL"
                confidence = 50

            signals.append({
                "market_id": market_id,
                "market_question": whales[0]["market_question"],
                "direction": direction,
                "confidence": confidence,
                "whale_count": len(whales),
                "total_whale_volume": total_whale_volume,
                "yes_volume": total_yes,
                "no_volume": total_no,
                "generated_at": datetime.utcnow().isoformat(),
            })

        # Sort by confidence (strongest signals first)
        signals.sort(key=lambda s: s["confidence"], reverse=True)
        return signals

    def get_stats(self) -> Dict[str, Any]:
        """Summary statistics."""
        return {
            "total_whales_tracked": len(self.whale_data),
            "total_recent_activity": len(self.recent_activity),
            "total_volume": sum(
                w.get("total_volume", 0) for w in self.whale_data.values()
            ),
            "last_scan": self.last_scan_time,
        }

    async def close(self):
        await self._client.aclose()


# Singleton
whale_tracker = WhaleTracker()
