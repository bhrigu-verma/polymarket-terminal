
import asyncio
from app.services.scraper.investing_com_scraper import scrape_investing_com_cloudscraper
from loguru import logger

async def test_scrapers_cloudscraper():
    logger.info("Starting Cloudscraper Tests...")
    
    logger.info("Testing Investing.com (Cloudscraper)...")
    investing_data = await scrape_investing_com_cloudscraper()
    if not investing_data:
        logger.warning("No data returned from Investing.com (Cloudscraper)")
    else:
        for item in investing_data:
            logger.info(f"Investing.com: {item}")
        
if __name__ == "__main__":
    asyncio.run(test_scrapers_cloudscraper())
