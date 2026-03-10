import asyncio
import logging
import sys
import os

# Ensure backend directory is in python path
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.dirname(os.path.dirname(current_dir)) # Up one level from scripts, then one from backend if needed? No, wait.
# structure: backend/scripts/run_pipeline.py
# we want valid imports from backend/app
# so we need backend/ in sys.path? No, usually we run from root.
# If running python backend/scripts/run_pipeline.py from root, then root is in path.
# But if running python scripts/run_pipeline.py from backend/, then backend is in path.

# Let's make it robust: add the parent directory of 'scripts' (which is 'backend') to path.
# And also the parent of 'backend' (root) if needed?
# Actually, the app expects to be imported as 'app.foo'. This implies 'backend' folder must be in sys.path or run from within backend.
# The user usually runs: export PYTHONPATH=$(pwd)/backend
# So I'll assume that's set or set it here.

sys.path.append(os.path.join(current_dir, "..")) # Adds backend/


from app.services.news.processor import NewsProcessor
from app.core.db import init_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    logger.info("Initializing database...")
    await init_db()
    
    logger.info("Initializing NewsProcessor...")
    processor = NewsProcessor()
    
    logger.info("Running News Pipeline (Fetch -> Dedupe -> Save -> Analyze)...")
    try:
        count = await processor.run_pipeline()
        logger.info(f"Pipeline complete. Processed {count} new articles.")
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.run(main())
