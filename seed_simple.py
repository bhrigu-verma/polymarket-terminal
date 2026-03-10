"""
Clean seed script at root.
"""
import asyncio
import os
from datetime import datetime, timedelta

from app.core.db import AsyncSessionLocal
from app.models import NewsArticle, NewsSignal, Market

async def seed():
    async with AsyncSessionLocal() as session:
        print("Seeding news data...")
        # ... logic ...
        # I'll just use the same logic as before but simplified
        a1 = NewsArticle(
            source="Bloomberg",
            title="Fed Chair Signals Rate Cuts",
            summary="FED signaled cuts.",
            category="economics",
            fingerprint="fed_cut_demo_1",
            published_at=datetime.utcnow()
        )
        session.add(a1)
        await session.commit()
        await session.refresh(a1)
        
        s1 = NewsSignal(
            news_article_id=a1.id,
            market_id="fed_cut",
            market_question="Will Fed cut rates?",
            headline=a1.title,
            relevance_score=0.9,
            impact_direction="bullish",
            impact_magnitude=0.8,
            confidence=0.9,
            suggested_action="buy_yes",
            status="active"
        )
        session.add(s1)
        await session.commit()
        print("Done!")

if __name__ == "__main__":
    asyncio.run(seed())
