"""
End-to-end test of the AlphaTerminal Phase 1 & 2:
ForexFactory Scraper -> Redis Streams -> AI Sentiment Analysis
"""
import asyncio
from loguru import logger
from app.services.scraper.forexfactory import scrape_forexfactory
from app.services.scraper.manager import manager
from app.services.ai.sentiment import analyze_sentiment
from app.services.scraper.redis_publisher import news_publisher

async def test_phase_1_and_2():
    """
    Test the complete pipeline:
    1. Scrape ForexFactory
    2. Publish to Redis
    3. Analyze with AI
    """
    logger.info("=" * 80)
    logger.info("PHASE 1 & 2 END-TO-END TEST")
    logger.info("=" * 80)
    
    # Step 1: Test ForexFactory Scraper
    logger.info("\n[STEP 1] Testing ForexFactory Scraper...")
    news_items = await scrape_forexfactory()
    
    if not news_items:
        logger.error("No news items scraped from ForexFactory!")
        return
        
    logger.success(f"Scraped {len(news_items)} items from ForexFactory")
    
    # Step 2: Test Redis Publishing
    logger.info("\n[STEP 2] Testing Redis Stream Publishing...")
    await news_publisher.connect()
    
    if news_publisher.redis_client:
        published = await news_publisher.publish_batch(news_items)
        logger.success(f"Published {published} items to Redis stream 'news:raw'")
    else:
        logger.warning("Redis not available, skipping publishing")
    
    # Step 3: Test AI Sentiment Analysis on headlines
    logger.info("\n[STEP 3] Testing AI Sentiment Analysis...")
    
    # Analyze first 3 high-impact items
    high_impact_items = [item for item in news_items if item.get('impact') == 'High'][:3]
    
    if not high_impact_items:
        logger.warning("No high-impact items found, using first 3 items")
        high_impact_items = news_items[:3]
    
    for item in high_impact_items:
        headline = item.get('headline', '')
        logger.info(f"\nAnalyzing: {headline}")
        
        result = await analyze_sentiment(headline)
        
        if 'error' in result:
            logger.error(f"AI Analysis failed: {result['error']}")
        else:
            logger.success(f"Impact Score: {result.get('impact_score', 0)}")
            logger.info(f"Confidence: {result.get('confidence', 0)}%")
            logger.info(f"Sentiment: {result.get('sentiment_label', 'unknown')}")
            logger.info(f"Markets: {result.get('relevant_markets', [])}")
            logger.info(f"Urgency: {result.get('urgency', 'unknown')}")
            logger.info(f"Processing Time: {result.get('processing_time_ms', 0)}ms")
    
    # Cleanup
    await news_publisher.disconnect()
    
    logger.info("\n" + "=" * 80)
    logger.success("PHASE 1 & 2 TEST COMPLETE")
    logger.info("=" * 80)

if __name__ == "__main__":
    asyncio.run(test_phase_1_and_2())
