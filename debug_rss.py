import asyncio
import sys
import os
from datetime import datetime, timezone

# Ensure backend path
sys.path.append(os.path.join(os.getcwd(), "backend"))

from app.services.news.rss_ingestor import RSSIngestor

async def debug_ingestor():
    print("Initializing ingestor...")
    ingestor = RSSIngestor(max_age_hours=168) # 1 week
    print(f"Fetching articles (cutoff: {ingestor.max_age_hours} hours)...")
    articles = await ingestor.fetch_all()
    print(f"Total articles fetched: {len(articles)}")
    if articles:
        print(f"First article: {articles[0]['title']} ({articles[0]['published_at']})")
    else:
        # Check if it's a parsing issue or date issue
        print("No articles. Trying with very large cutoff...")
        ingestor.max_age_hours = 8760 # 1 year
        articles = await ingestor.fetch_all()
        print(f"Articles with 1 year cutoff: {len(articles)}")

if __name__ == "__main__":
    asyncio.run(debug_ingestor())
