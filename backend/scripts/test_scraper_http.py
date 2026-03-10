
import asyncio
from app.services.scraper.investing_com_http import scrape_investing_com_http
from loguru import logger

async def test_scrapers_http():
    logger.info("Starting HTTP Scraper Tests...")
    
    logger.info("Testing Investing.com (HTTP)...")
    investing_data = await scrape_investing_com_http()
    if not investing_data:
        logger.warning("No data returned from Investing.com (HTTP)")
    else:
        for item in investing_data:
            logger.info(f"Investing.com: {item}")
        
if __name__ == "__main__":
    asyncio.run(test_scrapers_http())
