"""
News processing pipeline service.

Orchestrates fetching news from ingestors, deduplicating against the database,
and triggering AI analysis for new articles.
"""
import asyncio
from datetime import datetime, timedelta, timezone
from typing import List

from loguru import logger
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert

from app.core.db import AsyncSessionLocal
from app.models.news import NewsArticle, NewsSignal
from app.services.news.rss_ingestor import rss_ingestor
from app.services.ai.ollama import ollama_client

# Dummy markets if none exist (for demonstration)
DEFAULT_MARKETS = [
    "Will Bitcoin hit $100k in 2026?",
    "Will the Fed cut rates in March 2026?",
    "Will Donald Trump win the 2028 election?",
    "Will Ethereum flip Bitcoin?"
]


class NewsProcessor:
    """
    Orchestrates the news processing pipeline.
    """

    def __init__(self):
        self.ingestor = rss_ingestor
        self.ai = ollama_client

    async def run_pipeline(self) -> int:
        """
        Run the full news processing pipeline:
        1. Fetch articles from all sources
        2. Filter duplicates
        3. Save new articles to DB
        4. Trigger AI analysis (async)
        
        Returns:
            Number of new articles processed
        """
        logger.info("Starting news processing pipeline...")
        
        # 0. Ensure AI model is ready
        # asyncio.create_task(self.ai.ensure_model_pulled()) 
        # Skipping auto-pull to avoid blocking, assumes user has 'mistral' or 'llama2'
        
        # 1. Fetch
        raw_articles = await self.ingestor.fetch_all()
        if not raw_articles:
            logger.info("No articles fetched.")
            return 0

        # 2. Process and Save
        new_count = await self._save_new_articles(raw_articles)
        
        if new_count > 0:
            logger.info(f"Successfully saved {new_count} new articles")
        else:
            logger.info("No new articles found")

        # 3. Always try to process pending articles (in case previous run failed)
        processed_count = await self.process_pending_articles()
        logger.info(f"AI analyzed {processed_count} articles")

        return new_count

    def _serialize_for_json(self, data: dict) -> dict:
        """Helper to make dict JSON serializable (converts datetimes)."""
        serializable = {}
        for k, v in data.items():
            if isinstance(v, datetime):
                serializable[k] = v.isoformat()
            elif isinstance(v, dict):
                serializable[k] = self._serialize_for_json(v)
            elif isinstance(v, list):
                serializable[k] = [
                    self._serialize_for_json(i) if isinstance(i, dict) else i.isoformat() if isinstance(i, datetime) else i
                    for i in v
                ]
            else:
                serializable[k] = v
        return serializable

    async def _save_new_articles(self, articles: List[dict]) -> int:
        """
        Bulk upsert articles into the database.
        Returns the number of *new* articles inserted.
        """
        async with AsyncSessionLocal() as session:
            # We use ON CONFLICT DO NOTHING to handle duplicates efficiently
            # The 'fingerprint' column is unique
            
            # Prepare values for bulk insert
            values = []
            for a in articles:
                # Normalize published_at to be naive (UTC)
                pub_at = a.get("published_at")
                if pub_at and pub_at.tzinfo:
                    pub_at = pub_at.astimezone(timezone.utc).replace(tzinfo=None)
                
                values.append({
                    "source": a["source"],
                    "source_url": a.get("source_url"),
                    "title": a["title"],
                    "summary": a.get("summary"),
                    "content": a.get("summary"), # Fallback content
                    "author": a.get("author"),
                    "category": a.get("category"),
                    "published_at": pub_at,
                    "fingerprint": a["fingerprint"],
                    "raw_data": self._serialize_for_json(a),
                    "created_at": datetime.utcnow(),
                    "processed": False
                })
            
            if not values:
                return 0

            stmt = insert(NewsArticle).values(values)
            stmt = stmt.on_conflict_do_nothing(index_elements=['fingerprint'])

            result = await session.execute(stmt)
            await session.commit()
            
            # rowcount gives the number of rows actually inserted
            return result.rowcount

    async def process_pending_articles(self, batch_size: int = 5) -> int:
        """
        Fetch unprocessed articles and run AI analysis on them.
        """
        async with AsyncSessionLocal() as session:
            # Get pending articles
            stmt = select(NewsArticle).where(NewsArticle.processed == False).limit(batch_size)
            result = await session.execute(stmt)
            articles = result.scalars().all()

            if not articles:
                return 0

            # Get active markets (mock for now, or fetch from DB if Market model populated)
            # real_markets = await self._get_active_markets(session)
            # markets = real_markets if real_markets else DEFAULT_MARKETS
            markets = DEFAULT_MARKETS

            processed_count = 0
            for article in articles:
                try:
                    logger.info(f"Analyzing: {article.title[:50]}...")
                    analysis = await self.ai.analyze_news_impact(
                        headline=article.title, 
                        summary=article.summary or "", 
                        market_questions=markets
                    )

                    if analysis and analysis.get("relevant_market_question"):
                        # Create signal
                        signal = NewsSignal(
                            news_article_id=article.id,
                            market_id="mock_market_id", # We use a mock ID since we don't have real market sync yet
                            market_question=analysis["relevant_market_question"],
                            headline=article.title,
                            relevance_score=analysis.get("confidence", 0.5), # Using confidence as proxy for relevance
                            impact_direction=analysis.get("impact_direction", "neutral"),
                            impact_magnitude=analysis.get("confidence", 0.5), # simplified
                            confidence=analysis.get("confidence", 0.5),
                            suggested_action=analysis.get("suggested_action", "none"),
                            status="active"
                        )
                        session.add(signal)
                        logger.info(f"Found signal: {analysis['impact_direction']} on {analysis['relevant_market_question']}")

                    # Mark as processed
                    article.processed = True
                    article.embedding = None # We haven't implemented embedding generation yet
                    processed_count += 1
                    
                except Exception as e:
                    logger.error(f"Failed to analyze article {article.id}: {e}")
            
            await session.commit()
            return processed_count

# Singleton
news_processor = NewsProcessor()
