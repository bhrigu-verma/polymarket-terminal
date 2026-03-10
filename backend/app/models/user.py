"""
Database models for Polymarket Terminal.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey,
    Text, Index, Enum, JSON
)
from sqlalchemy.orm import relationship

from app.core.db import Base


class User(Base):
    """User model for authentication and subscription management."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    # Subscription
    tier = Column(Enum("free", "pro", "enterprise", name="tier_enum"), default="free")
    subscription_expires_at = Column(DateTime, nullable=True)

    # Profile
    wallet_address = Column(String(100), unique=True, nullable=True)
    telegram_id = Column(String(50), unique=True, nullable=True)

    # Settings
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    preferred_exchange = Column(String(50), default="polymarket")

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login_at = Column(DateTime, nullable=True)

    # Relationships
    positions = relationship("Position", back_populates="user", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="user", cascade="all, delete-orphan")
    trades = relationship("Trade", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', tier='{self.tier}')>"
