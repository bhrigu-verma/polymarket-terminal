"""
Whale scanning background tasks.

Periodically scans for whale activity and generates trading signals.
"""
from loguru import logger

from app.tasks.celery_app import celery_app
from app.services.ai.whale_tracker import whale_tracker
from app.services.notifications.telegram import telegram_notifier
from app.core.cache import cache


@celery_app.task(bind=True, name="app.tasks.whale_scanner.scan_whales")
def scan_whales(self):
    """Scan for whale activity and generate signals."""
    import asyncio

    async def _scan():
        logger.info("Starting whale scan...")

        try:
            # Get cached markets
            markets = await cache.get_cached_markets()
            if not markets:
                logger.warning("No markets in cache, skipping whale scan")
                return {"error": "No markets available"}

            # Mock recent trades (in production, fetch from exchange APIs)
            recent_trades = {}  # Would be populated from exchange APIs

            # Scan for whale activity
            signals = await whale_tracker.scan_markets(markets, recent_trades)

            # Send notifications for high-confidence signals
            for signal in signals[:5]:
                if signal.confidence >= 0.8:
                    await telegram_notifier.send_whale_alert(
                        whale_name=signal.whale_alias or signal.whale_address[:10],
                        market_name=signal.market_name,
                        action=signal.action,
                        amount=signal.estimated_win_rate * 10000,  # Approximate
                    )

            logger.info(f"Found {len(signals)} whale signals")

            return {
                "signals_found": len(signals),
                "top_signals": [whale_tracker.to_dict(s) for s in signals[:3]],
            }

        except Exception as e:
            logger.error(f"Error in whale scan: {e}")
            return {"error": str(e)}

    return asyncio.run(_scan())


@celery_app.task(name="app.tasks.whale_scanner.track_wallet")
def track_wallet(wallet_address: str):
    """Track a specific wallet for whale activity."""
    logger.info(f"Tracking wallet: {wallet_address}")

    # In production, would set up blockchain monitoring or exchange API watch

    return {
        "status": "tracking",
        "wallet": wallet_address,
    }
