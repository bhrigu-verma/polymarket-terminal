"""
API endpoints for news and signals.
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.security import get_current_user
from app.models.news import NewsSignal, NewsArticle
from app.models.user import User


router = APIRouter()


@router.get("/signals", response_model=List[dict])
async def get_news_signals(
    limit: int = Query(50, ge=1, le=100),
    min_confidence: float = Query(0.0, ge=0.0, le=1.0),
    market_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    # user: User = Depends(get_current_user)  # Optional auth
):
    """
    Get recent news trading signals.
    """
    query = select(NewsSignal).where(NewsSignal.status == "active")

    if market_id:
        query = query.where(NewsSignal.market_id == market_id)
    
    if min_confidence > 0:
        query = query.where(NewsSignal.confidence >= min_confidence)

    query = query.order_by(desc(NewsSignal.created_at)).limit(limit)
    
    result = await db.execute(query)
    signals = result.scalars().all()
    
    return [
        {
            "id": s.id,
            "market_id": s.market_id,
            "market_question": s.market_question,
            "headline": s.headline,
            "impact_direction": s.impact_direction,
            "impact_magnitude": s.impact_magnitude,
            "confidence": s.confidence,
            "created_at": s.created_at,
            "suggested_action": s.suggested_action
        }
        for s in signals
    ]


@router.get("/articles", response_model=List[dict])
async def get_news_articles(
    limit: int = Query(20, ge=1, le=50),
    source: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Get raw news articles.
    """
    query = select(NewsArticle).order_by(desc(NewsArticle.published_at)).limit(limit)
    
    if source:
        query = query.where(NewsArticle.source == source)

    result = await db.execute(query)
    articles = result.scalars().all()

    return [
        {
            "id": a.id,
            "source": a.source,
            "title": a.title,
            "summary": a.summary,
            "published_at": a.published_at,
            "url": a.source_url
        }
        for a in articles
    ]
