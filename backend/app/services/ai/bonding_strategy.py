"""
Bonding strategy service for high-probability fixed-odds trading.

This service identifies markets with >95% probability where buying "Yes"
at a discount can yield high annualized returns when held to resolution.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from loguru import logger

from app.core.config import settings


@dataclass
class BondingOpportunity:
    """Represents a bonding strategy opportunity."""
    id: str
    market_id: str
    market_name: str
    platform: str
    probability: float
    current_price: float
    cost: float
    days_to_resolution: int
    gross_return_pct: float
    net_return_pct: float
    annualized_return_pct: float
    risk_level: str  # low, medium, high
    max_investment: float
    timestamp: datetime


class BondingStrategy:
    """
    Identifies bonding opportunities in prediction markets.

    Strategy: Buy YES when probability > 95% and hold until resolution.
    This creates a "bond-like" fixed return if the outcome occurs.

    Example:
    - Market at 96% probability ($0.96)
    - If you buy $10,000 and win, you get $10,417 (4.17% return)
    - Annualized: If 30 days to resolution, that's ~50% annualized
    """

    def __init__(
        self,
        min_probability: float = None,
        min_annualized_return: float = None,
    ):
        self.min_probability = min_probability or settings.bonding_min_probability
        self.min_annualized_return = min_annualized_return or 100.0  # 100% minimum

    def find_opportunities(
        self,
        markets: list[dict],
    ) -> list[BondingOpportunity]:
        """
        Find bonding opportunities in markets.

        Args:
            markets: List of market data with prices and dates

        Returns:
            List of bonding opportunities sorted by annualized return
        """
        opportunities = []

        for market in markets:
            try:
                opp = self._analyze_market(market)
                if opp and opp.annualized_return_pct >= self.min_annualized_return:
                    opportunities.append(opp)
            except Exception as e:
                logger.warning(f"Error analyzing market {market.get('id', 'unknown')}: {e}")
                continue

        # Sort by annualized return (highest first)
        opportunities.sort(key=lambda x: x.annualized_return_pct, reverse=True)

        return opportunities

    def _analyze_market(self, market: dict) -> Optional[BondingOpportunity]:
        """
        Analyze a single market for bonding opportunity.

        Args:
            market: Market data dictionary

        Returns:
            BondingOpportunity if viable, None otherwise
        """
        # Get current price
        yes_price = market.get("yes_price", 0)

        # Must be high probability (low price discount)
        if yes_price < self.min_probability:
            return None

        # Calculate days to resolution
        end_date = market.get("end_date")
        if not end_date:
            return None

        # Parse end date
        if isinstance(end_date, str):
            try:
                end_date = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
            except ValueError:
                return None

        # Calculate days until resolution
        now = datetime.utcnow()
        if end_date <= now:
            return None  # Already resolved

        days_to_resolution = (end_date - now).days
        if days_to_resolution < 1:
            return None  # Too close to resolution

        # Calculate returns
        # If probability is 96%, price is $0.96
        # If you win, you get $1.00 for each $0.96 invested
        gross_return = (1.0 - yes_price) / yes_price
        net_return = gross_return  # Assuming no fees for holding

        # Annualize the return
        # annual_return = (1 + return)^(365/days) - 1
        import math
        annualized_return = ((1 + gross_return) ** (365 / days_to_resolution) - 1) * 100

        # Determine risk level
        risk_level = self._calculate_risk(yes_price, days_to_resolution)

        # Calculate max investment (based on liquidity)
        liquidity = market.get("liquidity", 0)
        # Cap at 10% of liquidity or $10,000, whichever is lower
        max_investment = min(liquidity * 0.1, 10000)

        opp_id = f"bond_{market.get('id', 'unknown')}"

        return BondingOpportunity(
            id=opp_id,
            market_id=market.get("id", ""),
            market_name=market.get("question", "Unknown"),
            platform=market.get("platform", "unknown"),
            probability=yes_price,
            current_price=yes_price,
            cost=1.0 - yes_price,  # Discount from $1.00
            days_to_resolution=days_to_resolution,
            gross_return_pct=gross_return * 100,
            net_return_pct=net_return * 100,
            annualized_return_pct=annualized_return,
            risk_level=risk_level,
            max_investment=max_investment,
            timestamp=datetime.utcnow(),
        )

    def _calculate_risk(self, probability: float, days: int) -> str:
        """
        Calculate risk level for the opportunity.

        Risk factors:
        - Probability > 98%: Low risk (almost certain)
        - Probability 95-98%: Medium risk
        - Less than 30 days: Higher risk due to time
        """
        if probability >= 0.98:
            return "low"
        elif probability >= 0.95:
            if days <= 7:
                return "medium"  # Too much time risk
            return "low"
        elif probability >= 0.90:
            return "medium"
        else:
            return "high"

    def calculate_position_size(
        self,
        opportunity: BondingOpportunity,
        total_capital: float,
        risk_per_trade: float = 0.02,  # 2% of capital per trade
    ) -> dict:
        """
        Calculate optimal position size for a bonding opportunity.

        Uses Kelly criterion with adjustments for risk.

        Args:
            opportunity: The bonding opportunity
            total_capital: Total trading capital
            risk_per_trade: Risk tolerance per trade (default 2%)

        Returns:
            Position sizing recommendation
        """
        # Kelly fraction adjusted
        win_probability = opportunity.probability
        loss_probability = 1 - win_probability

        # Simplified Kelly: f* = (bp - q) / b
        # where b = odds, p = win probability, q = loss probability
        b = opportunity.gross_return_pct / 100
        q = loss_probability

        # Full Kelly
        kelly = (b * win_probability - q) / b if b > 0 else 0

        # Use half-Kelly for safety
        kelly = kelly * 0.5

        # Cap at maximum risk tolerance
        max_kelly = risk_per_trade
        kelly = min(kelly, max_kelly)

        # Calculate position size
        position_size = total_capital * kelly

        # Cap at opportunity max
        position_size = min(position_size, opportunity.max_investment)

        # Calculate expected return
        expected_return = (
            position_size * opportunity.gross_return_pct / 100
        )

        return {
            "position_size": round(position_size, 2),
            "kelly_fraction": round(kelly, 3),
            "expected_return": round(expected_return, 2),
            "risk_adjusted_return": round(
                expected_return * win_probability - position_size * risk_per_trade,
                2
            ),
            "break_even_probability": round(1 / (1 + b), 3),
        }

    def to_dict(self, opportunity: BondingOpportunity) -> dict:
        """Convert opportunity to dictionary for API response."""
        return {
            "id": opportunity.id,
            "market_id": opportunity.market_id,
            "market_name": opportunity.market_name,
            "platform": opportunity.platform,
            "probability": round(opportunity.probability, 4),
            "current_price": round(opportunity.current_price, 4),
            "discount": round(opportunity.cost, 4),
            "days_to_resolution": opportunity.days_to_resolution,
            "gross_return_pct": round(opportunity.gross_return_pct, 2),
            "net_return_pct": round(opportunity.net_return_pct, 2),
            "annualized_return_pct": round(opportunity.annualized_return_pct, 0),
            "risk_level": opportunity.risk_level,
            "max_investment": round(opportunity.max_investment, 2),
            "potential_profit": round(
                opportunity.max_investment * opportunity.gross_return_pct / 100,
                2
            ),
            "timestamp": opportunity.timestamp.isoformat(),
        }


# Singleton instance
bonding_strategy = BondingStrategy()
