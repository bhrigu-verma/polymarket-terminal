import asyncio
import logging
import sys
import os
from sqlalchemy import select

# Ensure backend path
sys.path.append(os.path.join(os.getcwd(), "backend"))

from app.services.news.processor import news_processor
from app.core.db import init_db, AsyncSessionLocal
from app.models.news import NewsArticle

logging.basicConfig(level=logging.INFO)

async def test_pipeline_execution():
    print("Initializing DB...")
    await init_db()
    
    print("Running Pipeline...")
    new_count = await news_processor.run_pipeline()
    print(f"Pipeline returned new_count: {new_count}")
    
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(NewsArticle))
        count = len(result.scalars().all())
        print(f"Current articles in DB: {count}")
        
    if count == 0:
        print("CRITICAL: DB is still empty after pipeline run.")

if __name__ == "__main__":
    asyncio.run(test_pipeline_execution())
