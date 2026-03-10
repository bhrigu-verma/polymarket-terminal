"""
Sentiment analysis service for market news and social media.

This service aggregates news, analyzes sentiment using AI/LLM,
and correlates sentiment with market price movements.
"""
import asyncio
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import httpx

from loguru import logger

from app.core.config import settings


@dataclass
class SentimentData:
    """Sentiment analysis result for a market."""
    market_id: str
    sentiment: str  # bullish, bearish, neutral
    score: float  # -1.0 to 1.0
    confidence: float  # 0.0 to 1.0
    news_count: int
    key_events: list[str]
    sources: list[str]
    timestamp: datetime


class SentimentAnalyzer:
    """
    Analyzes sentiment for prediction markets.

    Uses news aggregation and AI to determine market sentiment.
    """

    def __init__(self):
        self._client = httpx.AsyncClient(timeout=30.0)

    async def analyze_market(
        self,
        market_id: str,
        market_question: str,
    ) -> SentimentData:
        """
        Analyze sentiment for a specific market.

        Args:
            market_id: Market identifier
            market_question: Market question/description

        Returns:
            Sentiment analysis result
        """
        # Gather news
        news_items = await self._gather_news(market_question)

        if not news_items:
            return SentimentData(
                market_id=market_id,
                sentiment="neutral",
                score=0.0,
                confidence=0.0,
                news_count=0,
                key_events=[],
                sources=[],
                timestamp=datetime.utcnow(),
            )

        # Analyze sentiment
        sentiment, score, key_events = await self._analyze_with_ai(news_items)

        # Get unique sources
        sources = list(set(item.get("source", "unknown") for item in news_items))

        # Calculate confidence based on news count
        confidence = min(1.0, len(news_items) / 10.0)

        return SentimentData(
            market_id=market_id,
            sentiment=sentiment,
            score=score,
            confidence=confidence,
            news_count=len(news_items),
            key_events=key_events,
            sources=sources,
            timestamp=datetime.utcnow(),
        )

    async def _gather_news(self, query: str) -> list[dict]:
        """
        Gather news related to the market.

        In production, this would query news APIs like NewsAPI, GDELT, etc.
        """
        # For demo, return sample data
        # In production, integrate with real news APIs

        # Try NewsAPI if configured
        if settings.openai_api_key:
            try:
                # Would query NewsAPI here
                pass
            except Exception as e:
                logger.warning(f"NewsAPI error: {e}")

        # Return sample news for demo
        return [
            {
                "title": f"Recent development on {query}",
                "description": "Positive news related to the market event",
                "source": "Sample News",
                "published_at": datetime.utcnow().isoformat(),
                "url": "https://example.com",
            }
        ]

    async def _analyze_with_ai(
        self,
        news_items: list[dict],
    ) -> tuple[str, float, list[str]]:
        """
        Use AI to analyze sentiment from news.

        Args:
            news_items: List of news articles

        Returns:
            Tuple of (sentiment, score, key_events)
        """
        if not news_items:
            return "neutral", 0.0, []

        # Try using Ollama for local analysis
        if settings.ollama_url:
            try:
                sentiment, score, events = await self._analyze_with_ollama(news_items)
                return sentiment, score, events
            except Exception as e:
                logger.warning(f"Ollama analysis failed: {e}")

        # Fallback to simple keyword-based analysis
        return self._keyword_analysis(news_items)

    async def _analyze_with_ollama(
        self,
        news_items: list[dict],
    ) -> tuple[str, float, list[str]]:
        """Analyze sentiment using Ollama local LLM."""
        # Build prompt
        news_text = "\n".join(
            f"- {item.get('title', '')}: {item.get('description', '')}"
            for item in news_items[:5]
        )

        prompt = f"""Analyze the sentiment for this prediction market based on recent news:

{news_text}

Provide a JSON response with:
{{
  "sentiment": "bullish" or "bearish" or "neutral",
  "score": -1.0 to 1.0,
  "key_events": ["list of key events that could affect the market"]
}}

Respond with ONLY valid JSON."""

        try:
            response = await self._client.post(
                f"{settings.ollama_url}/api/generate",
                json={
                    "model": "llama3.2:3b",
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=30.0,
            )

            if response.status_code == 200:
                result = response.json()
                import json

                try:
                    analysis = json.loads(result.get("response", "{}"))
                    return (
                        analysis.get("sentiment", "neutral"),
                        analysis.get("score", 0.0),
                        analysis.get("key_events", []),
                    )
                except json.JSONDecodeError:
                    pass

        except Exception as e:
            logger.warning(f"Ollama request failed: {e}")

        # Fallback to keyword analysis
        return self._keyword_analysis(news_items)

    def _keyword_analysis(self, news_items: list[dict]) -> tuple[str, float, list[str]]:
        """Simple keyword-based sentiment analysis."""
        bullish_keywords = {
            "win", "victory", "pass", "approve", "success", "grow",
            "increase", "rise", "up", "positive", "bullish", "gain",
            "profit", "rally", "breakthrough", "launch", "deal",
        }
        bearish_keywords = {
            "lose", "fail", "reject", "decline", "drop", "down",
            "negative", "bearish", "loss", "crash", "ban", "delay",
            "concern", "risk", "warning", "lawsuit", "investigation",
        }

        score = 0.0
        key_events = []

        for item in news_items:
            text = f"{item.get('title', '')} {item.get('description', '')}".lower()

            for keyword in bullish_keywords:
                if keyword in text:
                    score += 0.2
                    key_events.append(item.get("title", ""))

            for keyword in bearish_keywords:
                if keyword in text:
                    score -= 0.2
                    key_events.append(item.get("title", ""))

        # Clamp score
        score = max(-1.0, min(1.0, score))

        # Determine sentiment
        if score > 0.2:
            sentiment = "bullish"
        elif score < -0.2:
            sentiment = "bearish"
        else:
            sentiment = "neutral"

        return sentiment, score, key_events[:5]

    async def close(self):
        """Close HTTP client."""
        await self._client.aclose()

    def to_dict(self, sentiment: SentimentData) -> dict:
        """Convert sentiment to dictionary for API response."""
        return {
            "market_id": sentiment.market_id,
            "sentiment": sentiment.sentiment,
            "score": round(sentiment.score, 2),
            "confidence": round(sentiment.confidence, 2),
            "news_count": sentiment.news_count,
            "key_events": sentiment.key_events,
            "sources": sentiment.sources,
            "timestamp": sentiment.timestamp.isoformat(),
        }


# Singleton instance
sentiment_analyzer = SentimentAnalyzer()
