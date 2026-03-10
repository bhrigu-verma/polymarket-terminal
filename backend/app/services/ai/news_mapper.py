"""
AI News-to-Market Mapping Service.

Uses sentence-transformers to generate embeddings for news headlines and
Polymarket questions, then uses cosine similarity (via pgvector or local)
to find the most relevant markets for a given news story.
"""
from typing import List, Tuple

from loguru import logger
from sentence_transformers import SentenceTransformer, util
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class NewsMapper:
    """
    AI service to map news articles to prediction markets.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        """Lazy load the embedding model."""
        if self._model is None:
            logger.info(f"Loading embedding model: {self.model_name}")
            try:
                self._model = SentenceTransformer(self.model_name)
            except Exception as e:
                logger.error(f"Failed to load sentence-transformer model: {e}")
                raise e
        return self._model

    def encode(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts."""
        logger.debug(f"Encoding {len(texts)} texts...")
        embeddings = self.model.encode(texts, convert_to_tensor=False)
        return embeddings.tolist()

    def find_relevant_markets(
        self, 
        news_embedding: List[float], 
        market_embeddings: List[List[float]],
        market_ids: List[str],
        top_k: int = 5,
        threshold: float = 0.4
    ) -> List[Tuple[str, float]]:
        """
        Find markets relevant to a news article embedding.
        
        Args:
            news_embedding: The embedding of the news article.
            market_embeddings: List of embeddings for candidate markets.
            market_ids: List of market IDs corresponding to the embeddings.
            top_k: Number of top matches to return.
            threshold: Minimum similarity score (0-1).
            
        Returns:
            List of (market_id, score) tuples.
        """
        if not market_embeddings:
            return []

        # Calculate cosine similarities
        scores = util.cos_sim(news_embedding, market_embeddings)[0]
        
        # Get top k matches
        top_results = []
        for idx, score in enumerate(scores):
            if score >= threshold:
                top_results.append((market_ids[idx], score.item()))
        
        # Sort by score descending
        top_results.sort(key=lambda x: x[1], reverse=True)
        return top_results[:top_k]

# Singleton instance
news_mapper = NewsMapper()
