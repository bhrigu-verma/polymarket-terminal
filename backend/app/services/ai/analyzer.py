"""
AI News Analysis Service.

Coordinates the full AI pipeline:
1. Embeds news articles
2. Finds relevant markets via embedding similarity
3. Scores impact/sentiment using LLM or simple heuristics
4. Generates NewsSignal records
"""
import asyncio
from datetime import datetime, timedelta
from typing import List

from loguru import logger
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import AsyncSessionLocal
from app.models.market import Market
from app.models.news import NewsArticle, NewsSignal
from app.services.ai.news_mapper import news_mapper


class NewsAnalyzer:
    """
    Analyzes news articles to generate trading signals.
    """

    def __init__(self):
        self.mapper = news_mapper

    async def analyze_new_articles(self, limit: int = 50):
        """
        Process unprocessed news articles.
        Generates embeddings and finds relevant markets.
        """
        logger.info("Starting AI analysis for new articles...")
        
        async with AsyncSessionLocal() as session:
            # 1. Fetch unprocessed articles
            result = await session.execute(
                select(NewsArticle)
                .where(NewsArticle.processed == False)
                .limit(limit)
            )
            articles = result.scalars().all()
            
            if not articles:
                logger.info("No new articles to analyze.")
                return

            # 2. Get active markets and their embeddings (or generate them)
            # For MVP, we'll embed on the fly if needed, but ideally cache/store them
            # Fetch active markets from DB
            markets_result = await session.execute(
                select(Market).where(Market.status == 'active')
            )
            markets = markets_result.scalars().all()
            
            if not markets:
                logger.warning("No active markets found for matching.")
                return

            # Generate market embeddings (TODO: Cache this!)
            market_questions = [m.question for m in markets]
            market_ids = [m.id for m in markets]
            market_embeddings = self.mapper.encode(market_questions)

            processed_count = 0
            signals_created = 0

            for article in articles:
                try:
                    # 3. Embed article
                    # Use title + summary for embedding
                    text_to_embed = f"{article.title}. {article.summary or ''}"
                    article_embedding = self.mapper.encode([text_to_embed])[0]
                    
                    # 4. Find relevant markets
                    matches = self.mapper.find_relevant_markets(
                        article_embedding,
                        market_embeddings,
                        market_ids,
                        top_k=3,
                        threshold=0.45  # Tunable threshold
                    )

                    for market_id, score in matches:
                        # Find the market object
                        market = next(m for m in markets if m.id == market_id)
                        
                        # 5. Determine impact (TODO: Use LLM/impact scorer here)
                        # Placeholder logic for MVP
                        impact_direction = "neutral" 
                        impact_magnitude = 0.5
                        confidence = score  # Use similarity as confidence for now
                        
                        # Create signal
                        signal = NewsSignal(
                            news_article_id=article.id,
                            market_id=market.id,
                            market_question=market.question,
                            headline=article.title,
                            relevance_score=score,
                            impact_direction=impact_direction,
                            impact_magnitude=impact_magnitude,
                            confidence=confidence,
                            status="active",
                            created_at=datetime.utcnow()
                        )
                        session.add(signal)
                        signals_created += 1

                    # Mark article as processed
                    article.processed = True
                    article.embedding = article_embedding  # Save embedding if column type supports it (pgvector format)
                    processed_count += 1
                    
                except Exception as e:
                    logger.error(f"Error analyzing article {article.id}: {e}")
                    # Skip but don't crash loop

            await session.commit()
            logger.info(f"Analyzed {processed_count} articles, created {signals_created} signals.")

# Singleton
news_analyzer = NewsAnalyzer()
