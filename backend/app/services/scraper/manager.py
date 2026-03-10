
import asyncio
from typing import List, Dict, Any, Optional
from loguru import logger
from datetime import datetime
from app.services.scraper.redis_publisher import news_publisher

class ScraperManager:
    """
    Manager to orchestrate multiple news scrapers with Redis integration.
    """
    
    def __init__(self):
        self.running = False
        self.scrapers = []
        self.redis_connected = False
        
    def register_scraper(self, scraper_func):
        """Register a scraping function to the manager."""
        self.scrapers.append(scraper_func)
        logger.info(f"Registered scraper: {scraper_func.__name__}")
        
    async def start(self):
        """Start the scraping loop."""
        self.running = True
        logger.info("Starting Scraper Manager...")
        
        # Connect to Redis
        await news_publisher.connect()
        self.redis_connected = news_publisher.redis_client is not None
        
        # Main scraping loop
        while self.running:
            try:
                tasks = [self._run_scraper(scraper) for scraper in self.scrapers]
                await asyncio.gather(*tasks, return_exceptions=True)
            except Exception as e:
                logger.error(f"Error in scraping loop: {e}")
            
            # Wait before next cycle (10 seconds as per blueprint)
            await asyncio.sleep(10)
            
    async def stop(self):
        """Stop the scraping loop."""
        self.running = False
        await news_publisher.disconnect()
        logger.info("Stopping Scraper Manager...")

    async def _run_scraper(self, scraper_func):
        """Run a single scraper with error handling."""
        try:
            logger.debug(f"Running scraper: {scraper_func.__name__}")
            results = await scraper_func()
            if results:
                await self._process_results(results, scraper_func.__name__)
        except Exception as e:
            logger.error(f"Error in scraper {scraper_func.__name__}: {e}")
            
    async def _process_results(self, results: List[Dict[str, Any]], source: str):
        """Process and publish scraped results to Redis."""
        if not results:
            return
            
        logger.info(f"Processing {len(results)} items from {source}")
        
        # Publish to Redis if connected
        if self.redis_connected:
            published = await news_publisher.publish_batch(results)
            logger.success(f"Published {published}/{len(results)} items to Redis stream")
        else:
            logger.warning("Redis not connected, items not published")
            for item in results[:3]:  # Log first 3
                logger.info(f"  - {item.get('headline', 'N/A')[:60]}...")

manager = ScraperManager()
