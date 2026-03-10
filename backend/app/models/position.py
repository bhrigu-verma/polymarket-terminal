"""
Position model for tracking user positions.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Index, Enum
from sqlalchemy.orm import relationship

from app.core.db import Base


class Position(Base):
    """Position model for tracking user positions."""

    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    market_id = Column(String(100), ForeignKey("markets.id", ondelete="CASCADE"), nullable=False)

    # Position details
    outcome = Column(Enum("yes", "no", name="position_outcome_enum"), nullable=False)
    shares = Column(Float, nullable=False)
    avg_price = Column(Float, nullable=False)
    total_cost = Column(Float, nullable=False)

    # P&L
    current_value = Column(Float, nullable=True)
    realized_pnl = Column(Float, default=0)
    unrealized_pnl = Column(Float, default=0)

    # Status
    is_closed = Column(Boolean, default=False)
    closed_at = Column(DateTime, nullable=True)

    # Timestamps
    opened_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="positions")
    market = relationship("Market", back_populates="positions")

    __table_args__ = (
        Index("idx_position_user", "user_id"),
        Index("idx_position_market", "market_id"),
    )

    def __repr__(self) -> str:
        return f"<Position(id={self.id}, user_id={self.user_id}, market_id='{self.market_id}', shares={self.shares})>"
