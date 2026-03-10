"""
Alert model for user notifications.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Index, Enum
from sqlalchemy.orm import relationship

from app.core.db import Base


class Alert(Base):
    """Alert model for user notifications."""

    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    market_id = Column(String(100), ForeignKey("markets.id", ondelete="CASCADE"), nullable=True)

    # Alert configuration
    alert_type = Column(
        Enum("price_above", "price_below", "volume_spike", "whale", "arbitrage", "sentiment", "resolution", name="alert_type_enum"),
        nullable=False
    )
    condition = Column(String(50), nullable=True)
    target_value = Column(Float, nullable=True)

    # Status
    is_active = Column(Boolean, default=True)
    is_triggered = Column(Boolean, default=False)
    triggered_at = Column(DateTime, nullable=True)
    triggered_value = Column(Float, nullable=True)

    # Notification
    notification_sent = Column(Boolean, default=False)
    notification_channel = Column(Enum("telegram", "discord", "email", "webhook", name="alert_notification_channel_enum"), default="telegram")

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="alerts")
    market = relationship("Market", back_populates="alerts")

    __table_args__ = (
        Index("idx_alert_user", "user_id"),
        Index("idx_alert_market", "market_id"),
        Index("idx_alert_active", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<Alert(id={self.id}, user_id={self.user_id}, type='{self.alert_type}')>"
