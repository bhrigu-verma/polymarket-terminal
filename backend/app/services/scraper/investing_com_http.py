
import asyncio
import aiohttp
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from loguru import logger
import random
from datetime import datetime

# Mimic a real browser
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

async def scrape_investing_com_http() -> List[Dict[str, Any]]:
    """
    Scrape Investing.com Economic Calendar using HTTP requests + BeautifulSoup.
    Faster and more reliable than Playwright (if not blocked).
    """
    url = "https://www.investing.com/economic-calendar/"
    headers = {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/",
        "Cache-Control": "max-age=0",
        "Upgrade-Insecure-Requests": "1",
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, timeout=10) as response:
                if response.status != 200:
                    logger.error(f"Investing.com returned {response.status}")
                    return []
                
                html = await response.text()
                soup = BeautifulSoup(html, "lxml")
                
                # Table selector might change, need to be robust
                # Usually table id="economicCalendarData"
                table = soup.find("table", {"id": "economicCalendarData"})
                if not table:
                    logger.warning("Could not find economicCalendarData table")
                    return []
                
                rows = table.find_all("tr", class_="js-event-item")
                headlines = []
                
                for row in rows[:15]: # Limit to top 15
                    try:
                        event_cell = row.find("td", class_="event")
                        if not event_cell: continue
                        
                        headline = event_cell.get_text(strip=True)
                        time_cell = row.find("td", class_="time")
                        sentiment_cell = row.find("td", class_="sentiment")
                        actual_cell = row.find("td", class_="actual")
                        forecast_cell = row.find("td", class_="forecast")
                        
                        impact = "Low"
                        if sentiment_cell:
                            title = sentiment_cell.get("title", "")
                            if "High" in title: impact = "High"
                            elif "Moderate" in title: impact = "Medium"
                        
                        headlines.append({
                            "source": "investing_com",
                            "headline": headline,
                            "impact": impact,
                            "time": time_cell.get_text(strip=True) if time_cell else "",
                            "actual": actual_cell.get_text(strip=True) if actual_cell else "",
                            "forecast": forecast_cell.get_text(strip=True) if forecast_cell else "",
                            "timestamp": datetime.utcnow().isoformat()
                        })
                    except Exception as e:
                        logger.warning(f"Error parsing row: {e}")
                        continue
                
                logger.success(f"Scraped {len(headlines)} headlines from Investing.com (HTTP)")
                return headlines
                
    except Exception as e:
        logger.error(f"Error scraping Investing.com (HTTP): {e}")
        return []
