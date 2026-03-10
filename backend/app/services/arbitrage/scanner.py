"""
Real-Time Arbitrage Scanner
Continuously scans for arbitrage opportunities across:
1. Cross-exchange (Polymarket vs Kalshi)
2. Vacuum / logic-gap (related markets on Polymarket)
"""
import asyncio
from typing import List, Dict, Any
from loguru import logger
from datetime import datetime

from app.services.exchanges.polymarket import polymarket_client
from app.services.exchanges.kalshi import kalshi_client
from app.services.arbitrage.vacuum_detector import vacuum_detector


class ArbitrageScanner:
    """
    Main scanner that combines all arbitrage detection methods.
    """

    def __init__(self):
        self.active_opportunities: List[Dict[str, Any]] = []
        self.scan_count = 0
        self.last_scan_time: str = ""

    async def scan_once(self) -> List[Dict[str, Any]]:
        """
        Run a single scan cycle across all detection methods.
        Returns list of detected opportunities.
        """
        self.scan_count += 1
        self.last_scan_time = datetime.utcnow().isoformat()
        opportunities: List[Dict[str, Any]] = []

        # 1. Cross-exchange arbitrage
        try:
            cross_ex = await self.scan_cross_exchange()
            opportunities.extend(cross_ex)
            logger.debug(f"Cross-exchange scan found {len(cross_ex)} opportunities")
        except Exception as e:
            logger.error(f"Cross-exchange scan error: {e}")

        # 2. Vacuum / logic-gap arbitrage
        try:
            vacuum = await self.scan_vacuum()
            opportunities.extend(vacuum)
            logger.debug(f"Vacuum scan found {len(vacuum)} opportunities")
        except Exception as e:
            logger.error(f"Vacuum scan error: {e}")

        # Filter by minimum profit threshold (2%)
        valid = [
            opp
            for opp in opportunities
            if opp.get("expected_profit_pct", 0) >= 2.0
        ]

        # Sort by expected profit descending
        valid.sort(key=lambda x: x.get("expected_profit_pct", 0), reverse=True)

        # Keep top 10
        self.active_opportunities = valid[:10]

        if valid:
            logger.success(
                f"Scan #{self.scan_count}: Found {len(valid)} profitable opportunities "
                f"(best: {valid[0]['expected_profit_pct']:.1f}%)"
            )
        else:
            logger.debug(f"Scan #{self.scan_count}: No profitable opportunities")

        return self.active_opportunities

    async def scan_cross_exchange(self) -> List[Dict[str, Any]]:
        """
        Compare similar markets on Polymarket vs Kalshi.
        Looks for price differences > 2%.
        """
        opportunities = []

        try:
            # Fetch markets from both exchanges
            poly_markets = await polymarket_client.get_markets(limit=50)
            kalshi_markets = await kalshi_client.get_markets(limit=50)

            if not poly_markets or not kalshi_markets:
                logger.debug("One or both exchanges returned no markets")
                return []

            # Simple text-matching to find overlapping markets
            for pm in poly_markets:
                pm_question = (pm.get("question") or "").lower()
                pm_yes = pm.get("yes_price")
                if pm_yes is None:
                    continue

                for km in kalshi_markets:
                    km_question = (km.get("question") or "").lower()
                    km_yes = km.get("yes_price")
                    if km_yes is None:
                        continue

                    # Check if questions are similar (share enough words)
                    pm_words = set(pm_question.split())
                    km_words = set(km_question.split())
                    overlap = pm_words & km_words
                    # Need significant overlap (>= 4 meaningful words)
                    overlap -= {"the", "a", "an", "in", "of", "to", "will", "be", "by", "on", "at", "is"}
                    if len(overlap) < 4:
                        continue

                    price_diff = abs(pm_yes - km_yes)
                    if price_diff > 0.02:  # 2% minimum
                        buy_exchange = "kalshi" if km_yes < pm_yes else "polymarket"
                        sell_exchange = (
                            "polymarket" if km_yes < pm_yes else "kalshi"
                        )
                        opportunities.append(
                            {
                                "type": "CROSS_EXCHANGE",
                                "market_question": pm.get("question", ""),
                                "polymarket_id": pm["id"],
                                "kalshi_id": km["id"],
                                "polymarket_price": pm_yes,
                                "kalshi_price": km_yes,
                                "buy_exchange": buy_exchange,
                                "sell_exchange": sell_exchange,
                                "buy_price": min(pm_yes, km_yes),
                                "sell_price": max(pm_yes, km_yes),
                                "expected_profit_pct": round(price_diff * 100, 2),
                                "detected_at": datetime.utcnow().isoformat(),
                            }
                        )
        except Exception as e:
            logger.error(f"Cross-exchange scan failed: {e}")

        return opportunities

    async def scan_vacuum(self) -> List[Dict[str, Any]]:
        """
        Scan Polymarket for vacuum / logic-gap arbitrage.
        """
        try:
            markets = await polymarket_client.get_markets(limit=100)
            if not markets:
                logger.debug("No markets fetched from Polymarket for vacuum scan")
                return []
            return await vacuum_detector.scan(markets)
        except Exception as e:
            logger.error(f"Vacuum scan failed: {e}")
            return []

    async def scan_loop(self, interval_seconds: int = 30):
        """
        Continuous scanning loop. Runs every `interval_seconds`.
        """
        logger.info(f"Starting arbitrage scan loop (interval: {interval_seconds}s)")
        while True:
            try:
                await self.scan_once()
            except Exception as e:
                logger.error(f"Error in scan loop: {e}")
            await asyncio.sleep(interval_seconds)

    def get_active_opportunities(self) -> Dict[str, Any]:
        """Return current opportunities for the API layer."""
        return {
            "opportunities": self.active_opportunities,
            "scan_count": self.scan_count,
            "last_scan": self.last_scan_time,
        }


# Singleton
arb_scanner = ArbitrageScanner()
