
import asyncio
from typing import List, Dict, Any
from datetime import datetime
from playwright.async_api import async_playwright, Browser, Page
from playwright_stealth import stealth_async
from loguru import logger
import random

PROXY_POOL = []

async def scrape_fxstreet() -> List[Dict[str, Any]]:
    """
    Scrape FXStreet News for Forex and Crypto updates.
    Returns a list of news items.
    """
    url = "https://www.fxstreet.com/news"
    
    width = 1280 + random.randint(0, 100)
    height = 720 + random.randint(0, 100)
    
    proxy_server = random.choice(PROXY_POOL) if PROXY_POOL else None
    
    try:
        async with async_playwright() as p:
            browser_args = [
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
                "--no-first-run",
            ]
            
            launch_options = {
                "headless": True,
                "args": browser_args
            }
            if proxy_server:
                launch_options["proxy"] = {"server": proxy_server}
                
            browser: Browser = await p.chromium.launch(**launch_options)
            
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": width, "height": height},
                locale="en-US",
                timezone_id="America/New_York",
            )
            
            page: Page = await context.new_page()
            await stealth_async(page)
            
            logger.info(f"Navigating to {url}...")
            await page.goto(url, timeout=60000, wait_until="domcontentloaded")
            
            try:
                await page.wait_for_selector(".fxs_c_list_news_item", timeout=10000)
            except Exception:
                 logger.warning("Timeout waiting for selector .fxs_c_list_news_item, page might not have loaded correctly.")

            # Extract data
            headlines = await page.evaluate("""
                () => {
                    const items = document.querySelectorAll('.fxs_c_list_news_item');
                    return Array.from(items).slice(0, 15).map(item => {
                        const headline = item.querySelector('h3 a')?.textContent?.trim();
                        if (!headline) return null;
                        
                        return {
                            source: 'fxstreet',
                            headline: headline,
                            url: item.querySelector('h3 a')?.href,
                            time: item.querySelector('time')?.textContent?.trim(),
                            timestamp: new Date().toISOString()
                        };
                    }).filter(item => item !== null);
                }
            """)
            
            logger.success(f"Scraped {len(headlines)} headlines from FXStreet")
            await browser.close()
            return headlines
            
    except Exception as e:
        logger.error(f"Error scraping FXStreet: {e}")
        return []
