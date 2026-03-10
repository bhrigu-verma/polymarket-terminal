"""
FastAPI main application for Polymarket Terminal.

This is the entry point for the backend API server.
"""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.core.config import settings
from app.core.db import async_engine
from app.core.cache import cache
from app.api.v1.router import api_router


# Configure logging
logger.add(
    "logs/app.log",
    rotation="500 MB",
    retention="10 days",
    level="DEBUG" if settings.debug else "INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan handler for startup and shutdown events.
    """
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}, Debug: {settings.debug}")

    # Connect to Redis
    try:
        await cache.connect()
        logger.info("Redis connection established")
    except Exception as e:
        logger.warning(f"Failed to connect to Redis: {e}. Continuing without cache.")

    # Create database tables
    try:
        from app.core.db import init_db
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.warning(f"Failed to initialize database: {e}. Continuing.")

    # Start automated news ingestion background task
    import asyncio
    from app.services.news.processor import news_processor
    from app.services.scraper.manager import manager as scraper_manager
    from app.services.scraper.forexfactory import scrape_forexfactory
    from app.services.arbitrage.scanner import arb_scanner

    async def background_news_task():
        logger.info("Starting background news ingestion task...")
        while True:
            try:
                # Run the pipeline (Fetch -> Dedupe -> Save -> Analyze)
                await news_processor.run_pipeline()
                logger.info("News ingestion pipeline completed successfully")
            except Exception as e:
                logger.error(f"Error in background news task: {e}")
            
            # Wait for 10 minutes before next run
            await asyncio.sleep(600)
    
    async def background_scraper_task():
        """Background task for ForexFactory scraper with Redis publishing"""
        logger.info("Starting ForexFactory scraper background task...")
        
        # Register ForexFactory scraper
        scraper_manager.register_scraper(scrape_forexfactory)
        
        # Start the scraper manager (runs forever in a loop)
        try:
            await scraper_manager.start()
        except Exception as e:
            logger.error(f"Error in scraper manager: {e}")

    async def background_arbitrage_task():
        """Background task for arbitrage scanning (every 30 seconds)"""
        logger.info("Starting arbitrage scanner background task...")
        try:
            await arb_scanner.scan_loop(interval_seconds=30)
        except Exception as e:
            logger.error(f"Error in arbitrage scanner: {e}")

    # Start all background tasks
    asyncio.create_task(background_news_task())
    asyncio.create_task(background_scraper_task())
    asyncio.create_task(background_arbitrage_task())

    logger.info("Application started successfully")

    yield

    # Shutdown
    logger.info("Shutting down application...")

    # Disconnect from Redis
    try:
        await cache.disconnect()
        logger.info("Redis connection closed")
    except Exception as e:
        logger.warning(f"Error closing Redis connection: {e}")

    # Close database connections
    try:
        from app.core.db import close_db
        await close_db()
        logger.info("Database connections closed")
    except Exception as e:
        logger.warning(f"Error closing database connections: {e}")

    logger.info("Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    Professional Bloomberg-style terminal for Polymarket and Kalshi prediction markets.

    Features:
    - Real-time market data aggregation
    - AI-powered arbitrage detection
    - Whale tracking and copy trading signals
    - Advanced portfolio analytics
    - Customizable alerts and notifications

    ## Money-Making Tools
    This API provides programmatic access to:
    - **Arbitrage Scanner**: Detect cross-exchange price discrepancies
    - **Bonding Strategy**: High-probability fixed-odds trading
    - **Whale Tracking**: Follow successful large traders
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle uncaught exceptions globally."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "type": "internal_error",
        },
    )


# Health check endpoint
@app.get("/health")
async def health_check() -> dict:
    """
    Health check endpoint for monitoring and load balancers.

    Returns:
        dict: Health status of the application
    """
    return {
        "status": "healthy",
        "version": settings.app_version,
        "environment": settings.environment,
    }


# Readiness check endpoint
@app.get("/ready")
async def readiness_check() -> dict:
    """
    Readiness check endpoint for Kubernetes orchestration.

    Returns:
        dict: Readiness status including dependencies
    """
    checks = {
        "database": False,
        "cache": False,
    }

    # Check database
    try:
        from sqlalchemy import text
        async with async_engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        checks["database"] = True
    except Exception as e:
        logger.warning(f"Database health check failed: {e}")

    # Check cache
    try:
        if cache.redis:
            await cache.redis.ping()
            checks["cache"] = True
    except Exception as e:
        logger.warning(f"Cache health check failed: {e}")

    all_ready = all(checks.values())

    return {
        "status": "ready" if all_ready else "not_ready",
        "checks": checks,
    }


# Include API router
app.include_router(api_router, prefix=settings.api_prefix)


# Root endpoint
@app.get("/")
async def root() -> dict:
    """
    Root endpoint with API information.

    Returns:
        dict: API information and available endpoints
    """
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
        "ready": "/ready",
    }


# Metrics endpoint (for Prometheus)
@app.get("/metrics")
async def metrics() -> dict:
    """
    Basic metrics endpoint for monitoring.

    Returns:
        dict: Basic application metrics
    """
    return {
        "requests_total": 0,  # Would be implemented with proper metrics
        "active_connections": 0,
    }
