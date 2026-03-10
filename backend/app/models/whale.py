"""
Whale activity model for tracking large traders.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Index, Enum
from sqlalchemy.orm import relationship

from app.core.db import Base


class WhaleActivity(Base):
    """Whale activity model for tracking large traders."""

    __tablename__ = "whale_activities"

    id = Column(Integer, primary_key=True, index=True)
    market_id = Column(String(100), ForeignKey("markets.id", ondelete="CASCADE"), nullable=False)

    # Whale identification
    wallet_address = Column(String(100), nullable=False, index=True)
    is_known_whale = Column(Boolean, default=False)
    whale_alias = Column(String(100), nullable=True)

    # Activity details
    action_type = Column(Enum("buy_yes", "sell_yes", "buy_no", "sell_no", name="whale_action_enum"), nullable=False)
    shares = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    total_value = Column(Float, nullable=False)

    # Analysis
    estimated_win_rate = Column(Float, nullable=True)
    sentiment_score = Column(Float, nullable=True)

    # Timestamps
    detected_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    market = relationship("Market", back_populates="whale_activities")

    __table_args__ = (
        Index("idx_whale_wallet", "wallet_address"),
        Index("idx_whale_market", "market_id"),
        Index("idx_whale_detected", "detected_at"),
    )

    def __repr__(self) -> str:
        return f"<WhaleActivity(id={self.id}, wallet='{self.wallet_address[:10]}...', action='{self.action_type}', value=${self.total_value})>"
