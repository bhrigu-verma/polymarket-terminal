
import cloudscraper
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from loguru import logger
import random
from datetime import datetime
import asyncio

# Cloudscraper is synchronous, so we wrap it
def fetch_investing_com_sync() -> str:
    scraper = cloudscraper.create_scraper(
        browser={
            'browser': 'chrome',
            'platform': 'windows',
            'desktop': True
        }
    )
    url = "https://www.investing.com/economic-calendar/"
    try:
        response = scraper.get(url, timeout=15)
        if response.status_code != 200:
            logger.error(f"Investing.com returned {response.status_code}")
            return ""
        return response.text
    except Exception as e:
        logger.error(f"Error scraping Investing.com (Cloudscraper): {e}")
        return ""

async def scrape_investing_com_cloudscraper() -> List[Dict[str, Any]]:
    """
    Scrape Investing.com using Cloudscraper to bypass Cloudflare.
    """
    html = await asyncio.to_thread(fetch_investing_com_sync)
    
    if not html:
        return []
        
    try:
        soup = BeautifulSoup(html, "lxml")
        table = soup.find("table", {"id": "economicCalendarData"})
        
        if not table:
            # Maybe mobile view or different layout?
            logger.warning("Could not find economicCalendarData table")
            return []
            
        rows = table.find_all("tr", class_="js-event-item")
        headlines = []
        
        for row in rows[:15]: 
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
        
        logger.success(f"Scraped {len(headlines)} headlines from Investing.com (Cloudscraper)")
        return headlines
            
    except Exception as e:
        logger.error(f"Error parsing Investing.com HTML: {e}")
        return []
