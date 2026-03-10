
import asyncio
from app.services.scraper.investing_com import scrape_investing_com
from app.services.scraper.fxstreet import scrape_fxstreet
from loguru import logger

async def test_scrapers():
    logger.info("Starting Scraper Tests...")
    
    logger.info("Testing Investing.com Scraper...")
    investing_data = await scrape_investing_com()
    for item in investing_data:
        logger.info(f"Investing.com: {item}")
        
    logger.info("Testing FXStreet Scraper...")
    fxstreet_data = await scrape_fxstreet()
    for item in fxstreet_data:
        logger.info(f"FXStreet: {item}")
        
if __name__ == "__main__":
    asyncio.run(test_scrapers())
