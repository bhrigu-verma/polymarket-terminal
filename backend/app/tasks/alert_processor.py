"""
Alert processing background tasks.

Periodically checks and processes user alerts.
"""
from loguru import logger

from app.tasks.celery_app import celery_app
from app.services.notifications.telegram import telegram_notifier
from app.core.cache import cache


@celery_app.task(bind=True, name="app.tasks.alert_processor.process_alerts")
def process_alerts(self):
    """Process active user alerts and send notifications."""
    import asyncio

    async def _process():
        logger.info("Processing alerts...")

        # In production, would query database for active alerts
        # and check conditions against current market data

        # For demo, just log
        logger.info("Alert processing complete")

        return {"alerts_processed": 0}

    return asyncio.run(_process())


@celery_app.task(name="app.tasks.alert_processor.send_alert")
def send_alert_notification(alert_id: int, message: str):
    """Send an alert notification."""
    import asyncio

    async def _send():
        logger.info(f"Sending alert notification: {alert_id}")

        success = await telegram_notifier.send_alert(message)

        return {"alert_id": alert_id, "success": success}

    return asyncio.run(_send())


@celery_app.task(name="app.tasks.alert_processor.check_price_alert")
def check_price_alert(alert_id: int, market_id: str, target_price: float, condition: str):
    """Check if a price alert should trigger."""
    import asyncio

    async def _check():
        logger.info(f"Checking price alert: {alert_id} for market {market_id}")

        # Get current price from cache
        market = await cache.get_cached_market(market_id)
        if not market:
            return {"alert_id": alert_id, "triggered": False}

        current_price = market.get("yes_price", 0)

        # Check condition
        triggered = False
        if condition == "above" and current_price > target_price:
            triggered = True
        elif condition == "below" and current_price < target_price:
            triggered = True

        if triggered:
            logger.info(f"Price alert triggered: {alert_id}")
            # Would send notification and update alert status

        return {
            "alert_id": alert_id,
            "triggered": triggered,
            "current_price": current_price,
            "target_price": target_price,
        }

    return asyncio.run(_check())
