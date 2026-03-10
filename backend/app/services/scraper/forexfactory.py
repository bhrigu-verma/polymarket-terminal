
import cloudscraper
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from loguru import logger
from datetime import datetime
import asyncio

def fetch_forexfactory_sync() -> str:
    scraper = cloudscraper.create_scraper()
    # ForexFactory calendar
    url = "https://www.forexfactory.com/calendar?day=today"
    try:
        response = scraper.get(url, timeout=15)
        if response.status_code != 200:
            logger.error(f"ForexFactory returned {response.status_code}")
            return ""
        return response.text
    except Exception as e:
        logger.error(f"Error scraping ForexFactory: {e}")
        return ""

async def scrape_forexfactory() -> List[Dict[str, Any]]:
    """
    Scrape ForexFactory Calendar for high-impact economic events.
    """
    html = await asyncio.to_thread(fetch_forexfactory_sync)
    
    if not html:
        return []
        
    try:
        soup = BeautifulSoup(html, "lxml")
        calendar_table = soup.find("table", class_="calendar__table")
        
        if not calendar_table:
            logger.warning("Could not find ForexFactory calendar table")
            return []
            
        rows = calendar_table.find_all("tr", class_="calendar__row")
        events = []
        
        for row in rows:
            # Skip non-event rows
            if "newday" in row.get("class", []): continue
            
            try:
                # Extract Impact
                impact_span = row.find("span", class_="impact")
                impact = "Low"
                if impact_span:
                    impact_class = impact_span.get("class", [])
                    if "high" in str(impact_class) or "red" in str(impact_class): impact = "High"
                    elif "medium" in str(impact_class) or "orange" in str(impact_class): impact = "Medium"
                
                # Extract Event Name
                event_cell = row.find("td", class_="calendar__event")
                if not event_cell: continue
                event_name = event_cell.get_text(strip=True)
                
                # Extract Time
                time_cell = row.find("td", class_="calendar__time")
                event_time = time_cell.get_text(strip=True) if time_cell else ""
                
                # Extract Currency
                currency_cell = row.find("td", class_="calendar__currency")
                currency = currency_cell.get_text(strip=True) if currency_cell else ""
                
                # Extract Actual/Forecast
                actual_cell = row.find("td", class_="calendar__actual")
                actual = actual_cell.get_text(strip=True) if actual_cell else ""
                
                forecast_cell = row.find("td", class_="calendar__forecast")
                forecast = forecast_cell.get_text(strip=True) if forecast_cell else ""

                if not event_name: continue

                events.append({
                    "source": "forexfactory",
                    "headline": f"[{currency}] {event_name}",
                    "impact": impact,
                    "time": event_time,
                    "actual": actual,
                    "forecast": forecast,
                    "timestamp": datetime.utcnow().isoformat()
                })
            except Exception as e:
                continue
        
        logger.success(f"Scraped {len(events)} events from ForexFactory")
        return events
            
    except Exception as e:
        logger.error(f"Error parsing ForexFactory HTML: {e}")
        return []
