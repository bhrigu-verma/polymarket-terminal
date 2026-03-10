"""
Trade model for tracking executed trades.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index, Enum
from sqlalchemy.orm import relationship

from app.core.db import Base


class Trade(Base):
    """Trade model for tracking executed trades."""

    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    market_id = Column(String(100), ForeignKey("markets.id", ondelete="CASCADE"), nullable=False)

    # Trade details
    side = Column(Enum("buy", "sell", name="trade_side_enum"), nullable=False)
    outcome = Column(Enum("yes", "no", name="trade_outcome_enum"), nullable=False)
    price = Column(Float, nullable=False)
    shares = Column(Float, nullable=False)
    total_value = Column(Float, nullable=False)
    fees = Column(Float, default=0)

    # Order details
    order_type = Column(Enum("market", "limit", "conditional", name="trade_order_type_enum"), default="market")
    order_id = Column(String(100), nullable=True)

    # Status
    status = Column(Enum("pending", "filled", "cancelled", name="trade_status_enum"), default="filled")

    # Timestamps
    executed_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="trades")
    market = relationship("Market", back_populates="trades")

    __table_args__ = (
        Index("idx_trade_user", "user_id"),
        Index("idx_trade_market", "market_id"),
        Index("idx_trade_executed", "executed_at"),
    )

    def __repr__(self) -> str:
        return f"<Trade(id={self.id}, market_id='{self.market_id}', side='{self.side}', shares={self.shares})>"
