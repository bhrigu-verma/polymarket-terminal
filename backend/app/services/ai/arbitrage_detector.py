"""
Arbitrage detection service for finding cross-exchange opportunities.

This service scans for price discrepancies between Polymarket and Kalshi,
calculates profit potential after fees, and identifies actionable opportunities.
"""
import asyncio
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from loguru import logger

from app.core.config import settings
from app.core.cache import cache


@dataclass
class ArbitrageOpportunity:
    """Represents a detected arbitrage opportunity."""
    id: str
    market_name: str
    platform1: str
    platform2: str
    price1_yes: float
    price2_no: float
    total_cost: float
    gross_profit: float
    net_profit: float
    profit_pct: float
    fees_pct: float
    fees_total: float
    max_position_size: float
    timestamp: datetime


class ArbitrageDetector:
    """
    Detects arbitrage opportunities between prediction market exchanges.

    Strategy: Buy YES on one exchange + Buy NO on complementary exchange
    Profit = 1.00 - (YES_price + NO_price) - fees
    """

    def __init__(
        self,
        min_profit_pct: float = None,
        polymarket_fee_pct: float = None,
        kalshi_fee_pct: float = None,
    ):
        self.min_profit_pct = min_profit_pct or settings.min_arbitrage_profit_pct
        self.polymarket_fee_pct = polymarket_fee_pct or settings.polymarket_fee_pct
        self.kalshi_fee_pct = kalshi_fee_pct or settings.kalshi_fee_pct

    async def find_opportunities(
        self,
        polymarket_markets: list[dict],
        kalshi_markets: list[dict],
    ) -> list[ArbitrageOpportunity]:
        """
        Find arbitrage opportunities between two sets of markets.

        Args:
            polymarket_markets: List of Polymarket market data
            kalshi_markets: List of Kalshi market data

        Returns:
            List of arbitrage opportunities sorted by profit percentage
        """
        opportunities = []

        # Group markets by similar topics using simple keyword matching
        matched_pairs = self._match_markets(polymarket_markets, kalshi_markets)

        for pm_market, k_market in matched_pairs:
            try:
                opp = self._calculate_opportunity(pm_market, k_market)
                if opp and opp.profit_pct >= self.min_profit_pct:
                    opportunities.append(opp)
            except Exception as e:
                logger.warning(f"Error calculating arbitrage for {pm_market.get('question', 'unknown')}: {e}")
                continue

        # Sort by profit percentage (highest first)
        opportunities.sort(key=lambda x: x.profit_pct, reverse=True)

        # Cache results
        if opportunities:
            await self._cache_opportunities(opportunities)

        return opportunities

    def _match_markets(
        self,
        polymarket_markets: list[dict],
        kalshi_markets: list[dict],
    ) -> list[tuple[dict, dict]]:
        """
        Match markets between exchanges based on question similarity.

        Uses simple keyword extraction for now - can be improved with embeddings.
        """
        matches = []

        for pm in polymarket_markets:
            pm_question = pm.get("question", "").lower()
            pm_keywords = self._extract_keywords(pm_question)

            best_match = None
            best_score = 0

            for k in kalshi_markets:
                k_question = k.get("question", "").lower()
                k_keywords = self._extract_keywords(k_question)

                # Calculate keyword overlap
                overlap = len(pm_keywords & k_keywords)
                score = overlap / max(len(pm_keywords | k_keywords), 1)

                if score > best_score and score >= 0.3:  # Minimum 30% keyword match
                    best_score = score
                    best_match = k

            if best_match:
                matches.append((pm, best_match))

        return matches

    def _extract_keywords(self, text: str) -> set[str]:
        """Extract meaningful keywords from text."""
        # Simple keyword extraction - remove common words and extract entities
        common_words = {
            "will", "the", "a", "an", "is", "are", "was", "were",
            "be", "been", "being", "have", "has", "had", "do", "does",
            "did", "will", "would", "could", "should", "may", "might",
            "must", "shall", "can", "in", "on", "at", "by", "for",
            "with", "about", "against", "between", "into", "through",
            "during", "before", "after", "above", "below", "to", "from",
            "up", "down", "out", "off", "over", "under", "again",
            "further", "then", "once", "here", "there", "when", "where",
            "why", "how", "all", "each", "few", "more", "most", "other",
            "some", "such", "no", "nor", "not", "only", "own", "same",
            "so", "than", "too", "very", "just", "by", "2024", "2025",
            "2026", "2027", "2028", "2029", "2030",
        }

        # Extract words and filter
        words = text.replace("?", " ").replace(".", " ").replace(",", " ").split()
        keywords = {
            w.strip().lower()
            for w in words
            if len(w.strip()) > 2 and w.strip().lower() not in common_words
        }

        return keywords

    def _calculate_opportunity(
        self,
        pm_market: dict,
        k_market: dict,
    ) -> Optional[ArbitrageOpportunity]:
        """
        Calculate arbitrage opportunity details.

        Strategy:
        - Buy YES on platform 1
        - Buy NO on platform 2
        - Total cost = YES_price + NO_price
        - If total < 1.00, we make (1.00 - total - fees) profit
        """
        # Get prices
        pm_yes = pm_market.get("yes_price", 0)
        k_no = k_market.get("no_price", 0)

        if not pm_yes or not k_no:
            return None

        # Calculate costs
        total_cost = pm_yes + k_no
        if total_cost >= 1.0:
            return None  # No arbitrage opportunity

        # Calculate fees
        fees_pct = (self.polymarket_fee_pct + self.kalshi_fee_pct) / 100
        fees_total = total_cost * fees_pct

        # Calculate profits
        gross_profit = 1.0 - total_cost
        net_profit = gross_profit - fees_total
        profit_pct = (net_profit / total_cost) * 100 if total_cost > 0 else 0

        # Calculate max position (based on liquidity)
        min_liquidity = min(
            pm_market.get("liquidity", 0),
            k_market.get("liquidity", 0)
        )
        # Cap at $10,000 per position for safety
        max_position = min(min_liquidity * 0.1, 10000)

        opp_id = f"arb_{pm_market.get('id', 'unknown')}_{k_market.get('id', 'unknown')}"

        return ArbitrageOpportunity(
            id=opp_id,
            market_name=pm_market.get("question", "Unknown"),
            platform1="polymarket",
            platform2="kalshi",
            price1_yes=pm_yes,
            price2_no=k_no,
            total_cost=total_cost,
            gross_profit=gross_profit,
            net_profit=net_profit,
            profit_pct=profit_pct,
            fees_pct=fees_pct * 100,
            fees_total=fees_total,
            max_position_size=max_position,
            timestamp=datetime.utcnow(),
        )

    async def _cache_opportunities(self, opportunities: list[ArbitrageOpportunity]):
        """Cache opportunities for quick retrieval."""
        data = [
            {
                "id": opp.id,
                "market_name": opp.market_name,
                "platform1": opp.platform1,
                "platform2": opp.platform2,
                "price1_yes": opp.price1_yes,
                "price2_no": opp.price2_no,
                "total_cost": opp.total_cost,
                "net_profit": opp.net_profit,
                "profit_pct": opp.profit_pct,
                "fees_pct": opp.fees_pct,
                "max_position_size": opp.max_position_size,
                "timestamp": opp.timestamp.isoformat(),
            }
            for opp in opportunities
        ]

        await cache.cache_arbitrage_opportunities(data, ttl=10)
        logger.info(f"Cached {len(opportunities)} arbitrage opportunities")

    def to_dict(self, opportunity: ArbitrageOpportunity) -> dict:
        """Convert opportunity to dictionary for API response."""
        return {
            "id": opportunity.id,
            "market_name": opportunity.market_name,
            "platform1": opportunity.platform1,
            "platform2": opportunity.platform2,
            "price1_yes": round(opportunity.price1_yes, 4),
            "price2_no": round(opportunity.price2_no, 4),
            "total_cost": round(opportunity.total_cost, 4),
            "gross_profit": round(opportunity.gross_profit, 4),
            "net_profit": round(opportunity.net_profit, 4),
            "profit_pct": round(opportunity.profit_pct, 2),
            "fees_pct": round(opportunity.fees_pct, 2),
            "fees_total": round(opportunity.fees_total, 4),
            "max_position_size": round(opportunity.max_position_size, 2),
            "potential_profit": round(
                opportunity.net_profit * opportunity.max_position_size, 2
            ),
            "timestamp": opportunity.timestamp.isoformat(),
        }


# Singleton instance
arbitrage_detector = ArbitrageDetector()
