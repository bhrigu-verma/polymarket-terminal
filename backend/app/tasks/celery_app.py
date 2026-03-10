"""
Celery application configuration and tasks.

This module sets up background tasks for market scanning,
arbitrage detection, whale tracking, and other async operations.
"""
from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

# Create Celery app
celery_app = Celery(
    "polymarket_terminal",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.tasks.market_scanner",
        "app.tasks.arbitrage_scanner",
        "app.tasks.whale_scanner",
        "app.tasks.alert_processor",
    ],
)

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,

    # Task execution
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_time_limit=300,  # 5 minutes max
    task_soft_time_limit=240,  # 4 minutes soft limit

    # Worker settings
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,

    # Result backend
    result_expires=3600,  # 1 hour

    # Beat schedule (for periodic tasks)
    beat_schedule={
        # Scan markets every 30 seconds
        "scan-markets-30s": {
            "task": "app.tasks.market_scanner.scan_markets",
            "schedule": 30.0,
        },
        # Check arbitrage every 10 seconds
        "scan-arbitrage-10s": {
            "task": "app.tasks.arbitrage_scanner.scan_arbitrage",
            "schedule": 10.0,
        },
        # Scan whales every minute
        "scan-whales-1m": {
            "task": "app.tasks.whale_scanner.scan_whales",
            "schedule": 60.0,
        },
        # Process alerts every 30 seconds
        "process-alerts-30s": {
            "task": "app.tasks.alert_processor.process_alerts",
            "schedule": 30.0,
        },
        # Cleanup old data daily at 3am
        "cleanup-old-data": {
            "task": "app.tasks.maintenance.cleanup_old_data",
            "schedule": crontab(hour=3, minute=0),
        },
    },
)
