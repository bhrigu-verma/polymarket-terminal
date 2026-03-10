
import asyncio
from typing import List, Dict, Any
from datetime import datetime
from playwright.async_api import async_playwright, Browser, Page
from playwright_stealth import stealth_async
from loguru import logger
import random

# For demonstration, using free proxies or no proxy if none provided
# In production, this MUST use a rotating residential proxy pool
PROXY_POOL = [] 

async def scrape_investing_com() -> List[Dict[str, Any]]:
    """
    Scrape Investing.com Economic Calendar for real-time events.
    Returns a list of news items.
    """
    url = "https://www.investing.com/economic-calendar/"
    
    # Randomize viewport to avoid detection
    width = 1280 + random.randint(0, 100)
    height = 720 + random.randint(0, 100)
    
    proxy_server = random.choice(PROXY_POOL) if PROXY_POOL else None
    
    try:
        async with async_playwright() as p:
            # Simplified launch for debugging
            launch_options = {
                "headless": True,
                "args": ["--no-sandbox", "--disable-dev-shm-usage"]
            }
            if proxy_server:
                launch_options["proxy"] = {"server": proxy_server}
                
            browser: Browser = await p.chromium.launch(**launch_options)
            
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": width, "height": height},
            )
            
            page: Page = await context.new_page()
            # await stealth_async(page) # Temporarily disabled to debug crash
            
            logger.info(f"Navigating to {url}...")
            # Set a reasonable timeout
            await page.goto(url, timeout=60000, wait_until="domcontentloaded")
            
            # Wait for the table to load
            try:
                await page.wait_for_selector(".ecoCalContent", timeout=10000)
            except Exception:
                 logger.warning("Timeout waiting for selector .ecoCalContent, page might not have loaded correctly.")

            # Extract data
            headlines = await page.evaluate("""
                () => {
                    const items = document.querySelectorAll('.ecoCalContent .js-event-item');
                    return Array.from(items).slice(0, 15).map(item => {
                        const headline = item.querySelector('.event')?.textContent?.trim();
                        if (!headline) return null;
                        
                        return {
                            source: 'investing_com',
                            headline: headline,
                            impact: item.querySelector('.sentiment')?.getAttribute('title') || 'Low',
                            time: item.querySelector('.time')?.textContent?.trim(),
                            actual: item.querySelector('.actual')?.textContent?.trim(),
                            forecast: item.querySelector('.forecast')?.textContent?.trim(),
                            timestamp: new Date().toISOString()
                        };
                    }).filter(item => item !== null);
                }
            """)
            
            logger.success(f"Scraped {len(headlines)} headlines from Investing.com")
            return headlines
            
    except Exception as e:
        logger.error(f"Error scraping Investing.com: {e}")
        return []
