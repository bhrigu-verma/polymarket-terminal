
import asyncio
from app.services.scraper.forexfactory import scrape_forexfactory
from loguru import logger

async def test_scrapers_forex():
    logger.info("Starting ForexFactory Scraper Test...")
    
    data = await scrape_forexfactory()
    if not data:
        logger.warning("No data returned from ForexFactory")
    else:
        for item in data:
            logger.info(f"ForexFactory: {item}")
        
if __name__ == "__main__":
    asyncio.run(test_scrapers_forex())
