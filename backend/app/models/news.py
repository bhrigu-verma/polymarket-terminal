"""
Database models for the NewsAlpha news intelligence system.

Stores raw news articles, AI-generated trade signals, and market embeddings
for semantic matching between news headlines and Polymarket markets.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime,
    Text, JSON, Index, Enum, ForeignKey, UniqueConstraint,
)
from pgvector.sqlalchemy import Vector

from app.core.db import Base


class NewsArticle(Base):
    """Raw news article ingested from various sources."""

    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String(100), nullable=False)           # e.g. "reuters", "coindesk", "twitter"
    source_url = Column(Text, nullable=True)
    title = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    content = Column(Text, nullable=True)
    author = Column(String(200), nullable=True)
    category = Column(String(100), nullable=True)          # e.g. "politics", "crypto", "economics"
    published_at = Column(DateTime, nullable=True)

    # Deduplication
    fingerprint = Column(String(64), unique=True, nullable=False)  # SHA-256 of normalized title

    # AI Processing
    processed = Column(Boolean, default=False)
    embedding = Column(Vector(384), nullable=True)         # sentence-transformer embedding

    # Metadata
    raw_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_news_fingerprint", "fingerprint"),
        Index("idx_news_source", "source"),
        Index("idx_news_published", "published_at"),
        Index("idx_news_processed", "processed"),
        Index("idx_news_created", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<NewsArticle(id={self.id}, source='{self.source}', title='{self.title[:60]}')>"


class NewsSignal(Base):
    """AI-generated trade signal linking a news article to a Polymarket market."""

    __tablename__ = "news_signals"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Source references
    news_article_id = Column(Integer, ForeignKey("news_articles.id"), nullable=False)
    market_id = Column(String(100), nullable=False)        # Polymarket market ID

    # Signal details
    market_question = Column(Text, nullable=False)
    headline = Column(Text, nullable=False)

    # AI scoring
    relevance_score = Column(Float, nullable=False)        # 0-1, how relevant is the news to the market
    impact_direction = Column(
        Enum("bullish", "bearish", "neutral", name="impact_direction_enum"),
        nullable=False
    )
    impact_magnitude = Column(Float, nullable=False)       # 0-1, expected price change magnitude
    confidence = Column(Float, nullable=False)             # 0-1, overall confidence

    # Pre-calculated trade params
    suggested_action = Column(String(20), nullable=True)   # "buy_yes", "sell_yes", "buy_no", "sell_no"
    current_price = Column(Float, nullable=True)
    expected_price = Column(Float, nullable=True)
    suggested_size_usd = Column(Float, nullable=True)
    expected_profit_usd = Column(Float, nullable=True)

    # Status
    status = Column(
        Enum("pending", "active", "executed", "expired", "dismissed", name="signal_status_enum"),
        default="active"
    )

    # User interaction tracking
    views = Column(Integer, default=0)
    executions = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)

    __table_args__ = (
        Index("idx_signal_market", "market_id"),
        Index("idx_signal_status", "status"),
        Index("idx_signal_confidence", "confidence"),
        Index("idx_signal_created", "created_at"),
    )

    def __repr__(self) -> str:
        return (
            f"<NewsSignal(id={self.id}, market='{self.market_question[:40]}', "
            f"direction='{self.impact_direction}', confidence={self.confidence:.2f})>"
        )


class MarketEmbedding(Base):
    """Cached embedding for a Polymarket market question, used for semantic matching."""

    __tablename__ = "market_embeddings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    market_id = Column(String(100), unique=True, nullable=False)
    platform = Column(String(50), nullable=False)
    question = Column(Text, nullable=False)
    embedding = Column(Vector(384), nullable=False)        # sentence-transformer embedding
    yes_price = Column(Float, nullable=True)
    no_price = Column(Float, nullable=True)
    volume_24h = Column(Float, nullable=True)
    status = Column(String(20), default="active")

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_mktembedding_market", "market_id"),
        Index("idx_mktembedding_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<MarketEmbedding(market_id='{self.market_id}', question='{self.question[:40]}')>"
