"""
Market model for tracking prediction markets across exchanges.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON, Index, Enum
from sqlalchemy.orm import relationship

from app.core.db import Base


class Market(Base):
    """Market model for tracking prediction markets across exchanges."""

    __tablename__ = "markets"

    id = Column(String(100), primary_key=True)  # exchange-specific market ID
    platform = Column(Enum("polymarket", "kalshi", name="platform_enum"), nullable=False)
    question = Column(Text, nullable=False)

    # Pricing
    yes_price = Column(Float, nullable=True)
    no_price = Column(Float, nullable=True)
    last_price = Column(Float, nullable=True)

    # Volume & Liquidity
    volume_24h = Column(Float, default=0)
    volume_total = Column(Float, default=0)
    liquidity = Column(Float, default=0)

    # Market details
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    category = Column(String(100), nullable=True)
    tags = Column(JSON, nullable=True)

    # Status
    status = Column(Enum("active", "closed", "resolved", name="market_status_enum"), default="active")
    resolved_outcome = Column(String(50), nullable=True)

    # Dates
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    positions = relationship("Position", back_populates="market")
    trades = relationship("Trade", back_populates="market")
    alerts = relationship("Alert", back_populates="market")
    whale_activities = relationship("WhaleActivity", back_populates="market")

    __table_args__ = (
        Index("idx_market_platform", "platform"),
        Index("idx_market_status", "status"),
        Index("idx_market_volume", "volume_24h"),
        Index("idx_market_question", "question"),
        {"extend_existing": True},
    )

    def __repr__(self) -> str:
        return f"<Market(id='{self.id}', question='{self.question[:50]}', platform='{self.platform}')>"
