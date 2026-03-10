"""
Vacuum Detector - Finds logic gaps between related Polymarket markets.

Example:
- Market A: "BTC $100k by 2025" = 72% YES
- Market B: "BTC $100k by March" = 40% YES
If BTC hits $100k by March, it MUST hit it by 2025.
So Market A should be >= Market B. If not, that's a vacuum.
"""
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from loguru import logger
from datetime import datetime


# Hard-coded pairs of related markets (implication relationships)
# In production, these would be discovered dynamically or configured via UI.
IMPLICATION_PAIRS = [
    {
        "a_question_contains": "by 2025",
        "b_question_contains": "by March",
        "relation": "B_IMPLIES_A",  # If B happens, A must also happen
        "description": "Monthly deadline implies yearly deadline",
    },
    {
        "a_question_contains": "above 100",
        "b_question_contains": "above 150",
        "relation": "B_IMPLIES_A",  # If price > 150, then price > 100
        "description": "Higher threshold implies lower threshold",
    },
]

# Minimum gap threshold to flag an opportunity (5 cents = 5%)
MIN_GAP_THRESHOLD = 0.05


class VacuumDetector:
    """
    Detects arbitrage opportunities from logical inconsistencies
    between related prediction markets.
    """

    def __init__(self, min_gap: float = MIN_GAP_THRESHOLD):
        self.min_gap = min_gap
        self.opportunities: List[Dict[str, Any]] = []

    def detect_vacuum(
        self, market_a: Dict[str, Any], market_b: Dict[str, Any], relation: str
    ) -> Optional[Dict[str, Any]]:
        """
        Check if two markets violate their logical relationship.
        
        Args:
            market_a: The broader / easier-to-satisfy market
            market_b: The stricter / harder-to-satisfy market
            relation: "B_IMPLIES_A" means if B is true, A must be true
        """
        price_a = market_a.get("yes_price")
        price_b = market_b.get("yes_price")

        if price_a is None or price_b is None:
            return None

        if relation == "B_IMPLIES_A":
            # If B implies A, then P(A) >= P(B) always.
            # If P(A) < P(B) - threshold, that's a vacuum.
            if price_a < price_b - self.min_gap:
                gap = price_b - price_a
                return {
                    "type": "IMPLICATION_GAP",
                    "description": f'"{market_a["question"]}" should be >= "{market_b["question"]}"',
                    "market_a_id": market_a["id"],
                    "market_a_question": market_a["question"],
                    "market_a_price": price_a,
                    "market_b_id": market_b["id"],
                    "market_b_question": market_b["question"],
                    "market_b_price": price_b,
                    "gap": round(gap, 4),
                    "expected_profit_pct": round(gap * 100, 2),
                    "signal": "BUY_A_SELL_B",
                    "confidence": min(100, abs(gap) * 200),
                    "detected_at": datetime.utcnow().isoformat(),
                }

        return None

    def find_related_pairs(
        self, markets: List[Dict[str, Any]]
    ) -> List[Tuple[Dict, Dict, str]]:
        """
        Given a list of markets, find pairs that have a logical implication relationship.
        Uses pattern matching on real Polymarket question formats.
        
        Patterns detected:
        1. Price thresholds: "Bitcoin above $85,000" implies "Bitcoin above $75,000"
        2. Date deadlines: "reach $X by December" implies "reach $X by end of year"
        3. Fed rate changes: "decrease by 50+ bps" implies "decrease by 25 bps"
        """
        import re
        pairs = []
        
        # Parse price-threshold markets
        # Pattern: "Will the price of X be above $Y on Z?"
        # Pattern: "Will X reach $Y in Z?"
        price_pattern = re.compile(
            r"(?:price of |)(bitcoin|btc|ethereum|eth|sol|doge)\b.*?"
            r"(?:above|reach|hit)\s*\$?([\d,]+)",
            re.IGNORECASE
        )
        
        price_markets = []
        for m in markets:
            q = m.get("question", "")
            match = price_pattern.search(q)
            if match and m.get("yes_price") is not None:
                asset = match.group(1).upper()
                if asset == "BTC": asset = "BITCOIN"
                if asset == "ETH": asset = "ETHEREUM"
                threshold = float(match.group(2).replace(",", ""))
                price_markets.append({
                    "market": m,
                    "asset": asset,
                    "threshold": threshold,
                })
        
        # For same asset: higher threshold IMPLIES lower threshold
        # If "BTC above $150k" is YES, then "BTC above $85k" MUST be YES
        # So P(above $85k) >= P(above $150k) always
        for i, pm_a in enumerate(price_markets):
            for j, pm_b in enumerate(price_markets):
                if i == j:
                    continue
                if pm_a["asset"] != pm_b["asset"]:
                    continue
                # A is the lower threshold (broader/easier), B is higher (stricter)
                if pm_a["threshold"] < pm_b["threshold"]:
                    pairs.append((pm_a["market"], pm_b["market"], "B_IMPLIES_A"))
        
        # Parse Fed rate markets
        # "decrease by 50+ bps" implies "decrease by 25 bps"
        fed_pattern = re.compile(
            r"fed\b.*?(decrease|increase|no change).*?(\d+)\+?\s*bps",
            re.IGNORECASE
        )
        
        fed_markets = []
        for m in markets:
            q = m.get("question", "")
            match = fed_pattern.search(q)
            if match and m.get("yes_price") is not None:
                direction = match.group(1).lower()
                bps = int(match.group(2))
                fed_markets.append({
                    "market": m,
                    "direction": direction,
                    "bps": bps,
                })
        
        # "decrease by 50+ bps" implies "decrease by 25 bps"
        for i, fm_a in enumerate(fed_markets):
            for j, fm_b in enumerate(fed_markets):
                if i == j:
                    continue
                if fm_a["direction"] != fm_b["direction"]:
                    continue
                # A is smaller cut (broader), B is bigger cut (stricter)
                if fm_a["bps"] < fm_b["bps"]:
                    pairs.append((fm_a["market"], fm_b["market"], "B_IMPLIES_A"))
        
        return pairs

    async def scan(self, markets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Scan all markets for vacuum opportunities.
        """
        self.opportunities = []
        pairs = self.find_related_pairs(markets)
        logger.info(f"Found {len(pairs)} related market pairs to check")

        for m_a, m_b, relation in pairs:
            result = self.detect_vacuum(m_a, m_b, relation)
            if result:
                self.opportunities.append(result)
                logger.success(
                    f"VACUUM FOUND: {result['market_a_question'][:40]} vs "
                    f"{result['market_b_question'][:40]} | Gap: {result['gap']}"
                )

        return self.opportunities


# Singleton
vacuum_detector = VacuumDetector()
