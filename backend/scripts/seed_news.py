"""
Seed script to populate the database with sample news and trade signals.
"""
import asyncio
import sys
import os
from datetime import datetime, timedelta
import random

# Imports

from app.core.db import AsyncSessionLocal
from app.models import NewsArticle, NewsSignal, Market

async def seed_news():
    async with AsyncSessionLocal() as session:
        print("Seeding news data...")

        # 1. Create Sample Articles
        articles = [
            {
                "source": "Bloomberg",
                "title": "Fed Chair Powell Signals Rate Cuts Likely in September",
                "summary": "Federal Reserve Chair Jerome Powell indicated that the central bank is gaining confidence that inflation is moving sustainably toward 2%, clearing the way for rate cuts.",
                "category": "economics",
                "url": "https://bloomberg.com/sample",
                "fingerprint": "fed_cut_signal_sep_2025",
                "published_at": datetime.utcnow() - timedelta(hours=2)
            },
            {
                "source": "Coindesk",
                "title": "Bitcoin Surges Past $65k as ETF Inflows Hit Record High",
                "summary": "Spot Bitcoin ETFs recorded their highest single-day inflow since launch, driving the price of BTC above key resistance levels.",
                "category": "crypto",
                "url": "https://coindesk.com/sample",
                "fingerprint": "btc_etf_inflow_record",
                "published_at": datetime.utcnow() - timedelta(hours=5)
            },
            {
                "source": "Reuters",
                "title": "Trump Leads Biden by 4 Points in New Swing State Poll",
                "summary": "A new poll from Reuters/Ipsos shows Donald Trump expanding his lead in key battleground states including Pennsylvania and Michigan.",
                "category": "politics",
                "url": "https://reuters.com/sample",
                "fingerprint": "trump_poll_lead_swing_states",
                "published_at": datetime.utcnow() - timedelta(hours=1)
            },
            {
                "source": "The Verge",
                "title": "OpenAI Announces GPT-5 Release Date for November",
                "summary": "OpenAI has officially confirmed that its next-generation model, GPT-5, will be released to the public in November 2025.",
                "category": "technology",
                "url": "https://theverge.com/sample",
                "fingerprint": "gpt5_release_date",
                "published_at": datetime.utcnow() - timedelta(minutes=15)
            }
        ]

        db_articles = []
        for a in articles:
            # Check if exists
            # For simplicity in seed, just insert if empty table or ignore conflict
            article = NewsArticle(
                source=a["source"],
                title=a["title"],
                summary=a["summary"],
                category=a["category"],
                source_url=a["url"],
                fingerprint=a["fingerprint"],
                published_at=a["published_at"],
                processed=True
            )
            session.add(article)
            db_articles.append(article)
        
        await session.commit()
        # Refresh to get IDs
        for a in db_articles:
            await session.refresh(a)

        # 2. Create Sample Signals
        signals = [
            {
                "article": db_articles[0],
                "market_id": "fed_sep_cut",
                "market_question": "Will the Fed cut rates in September?",
                "direction": "bullish",
                "magnitude": 0.85,
                "confidence": 0.92,
                "action": "buy_yes"
            },
            {
                "article": db_articles[1],
                "market_id": "btc_70k_july",
                "market_question": "Bitcoin to hit $70k in July?",
                "direction": "bullish",
                "magnitude": 0.75,
                "confidence": 0.88,
                "action": "buy_yes"
            },
            {
                "article": db_articles[2],
                "market_id": "us_election_2024",
                "market_question": "Presidential Election Winner 2024",
                "direction": "bullish", # Bullish for Trump means buying Trump YES or Biden NO
                "magnitude": 0.65,
                "confidence": 0.81,
                "action": "buy_yes" # Implies Buy Trump YES
            }
        ]

        for s in signals:
            signal = NewsSignal(
                news_article_id=s["article"].id,
                market_id=s["market_id"],
                market_question=s["market_question"],
                headline=s["article"].title,
                relevance_score=0.95,
                impact_direction=s["direction"],
                impact_magnitude=s["magnitude"],
                confidence=s["confidence"],
                suggested_action=s["action"],
                status="active",
                created_at=datetime.utcnow()
            )
            session.add(signal)

        await session.commit()
        print("Seeding complete!")

if __name__ == "__main__":
    asyncio.run(seed_news())
