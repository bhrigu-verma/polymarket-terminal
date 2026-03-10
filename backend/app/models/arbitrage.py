"""
Arbitrage opportunity models.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Index, Enum

from app.core.db import Base


class ArbitrageOpportunity(Base):
    """Arbitrage opportunity model for storing detected opportunities."""

    __tablename__ = "arbitrage_opportunities"

    id = Column(Integer, primary_key=True, index=True)

    # Market pair
    market1_id = Column(String(100), nullable=False)
    market2_id = Column(String(100), nullable=False)
    platform1 = Column(String(50), nullable=False)
    platform2 = Column(String(50), nullable=False)

    # Prices
    price1_yes = Column(Float, nullable=False)
    price2_no = Column(Float, nullable=False)

    # Profit calculation
    total_cost = Column(Float, nullable=False)
    gross_profit = Column(Float, nullable=False)
    net_profit = Column(Float, nullable=False)
    profit_pct = Column(Float, nullable=False)

    # Fees
    fees_pct = Column(Float, nullable=False)
    platform1_fee = Column(Float, nullable=False)
    platform2_fee = Column(Float, nullable=False)

    # Status
    status = Column(Enum("active", "expired", "executed", name="arb_status_enum"), default="active")

    # Timestamps
    detected_at = Column(DateTime, default=datetime.utcnow)
    expired_at = Column(DateTime, nullable=True)

    __table_args__ = (
        Index("idx_arb_detected", "detected_at"),
        Index("idx_arb_profit", "profit_pct"),
    )

    def __repr__(self) -> str:
        return f"<ArbitrageOpportunity(id={self.id}, profit_pct={self.profit_pct:.2f}%, platforms='{self.platform1}'/'{self.platform2}')>"


class BondingOpportunity(Base):
    """Bonding strategy opportunity model."""

    __tablename__ = "bonding_opportunities"

    id = Column(Integer, primary_key=True, index=True)
    market_id = Column(String(100), ForeignKey("markets.id", ondelete="CASCADE"), nullable=False)

    # Market details
    probability = Column(Float, nullable=False)
    cost = Column(Float, nullable=False)
    days_to_resolution = Column(Integer, nullable=False)

    # Returns
    gross_return_pct = Column(Float, nullable=False)
    net_return_pct = Column(Float, nullable=False)
    annualized_return_pct = Column(Float, nullable=False)

    # Status
    is_active = Column(Boolean, default=True)

    # Timestamps
    detected_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<BondingOpportunity(id={self.id}, probability={self.probability:.2%}, annualized={self.annualized_return_pct:.0f}%)>"
