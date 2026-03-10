"""
Arbitrage scanning background tasks.

Periodically scans for arbitrage opportunities between exchanges.
"""
from loguru import logger

from app.tasks.celery_app import celery_app
from app.services.ai.arbitrage_detector import arbitrage_detector
from app.services.exchanges.polymarket import polymarket_client
from app.services.exchanges.kalshi import kalshi_client
from app.services.notifications.telegram import telegram_notifier
from app.core.cache import cache


@celery_app.task(bind=True, name="app.tasks.arbitrage_scanner.scan_arbitrage")
def scan_arbitrage(self):
    """Scan for arbitrage opportunities between exchanges."""
    import asyncio

    async def _scan():
        logger.info("Starting arbitrage scan...")

        try:
            # Fetch markets from both exchanges
            pm_markets = await polymarket_client.get_markets(limit=50)
            k_markets = await kalshi_client.get_markets(limit=50)

            # Find opportunities
            opportunities = await arbitrage_detector.find_opportunities(pm_markets, k_markets)

            # Filter to top opportunities
            top_opps = opportunities[:10]

            logger.info(f"Found {len(top_opps)} arbitrage opportunities")

            # Send notifications for significant opportunities
            for opp in top_opps:
                if opp.profit_pct >= 3.0:  # Only notify for >3% opportunities
                    await telegram_notifier.send_arbitrage_alert(
                        market_name=opp.market_name,
                        profit_pct=opp.profit_pct,
                        potential_profit=opp.net_profit * opp.max_position_size,
                    )

            return {
                "opportunities_found": len(opportunities),
                "top_opportunity": arbitrage_detector.to_dict(top_opps[0]) if top_opps else None,
            }

        except Exception as e:
            logger.error(f"Error in arbitrage scan: {e}")
            return {"error": str(e)}

    return asyncio.run(_scan())


@celery_app.task(name="app.tasks.arbitrage_scanner.check_opportunity")
def check_opportunity(opportunity_id: str):
    """Check if an arbitrage opportunity is still viable."""
    import asyncio

    async def _check():
        logger.info(f"Checking arbitrage opportunity: {opportunity_id}")

        # Get cached opportunity
        cached = await cache.get_cached_arbitrage()
        if not cached:
            return {"error": "Opportunity not found in cache"}

        # Find the specific opportunity
        opp = next((o for o in cached if o.get("id") == opportunity_id), None)
        if not opp:
            return {"error": "Opportunity not found"}

        # Re-check prices
        # In production, would fetch fresh prices and recalculate

        return {"opportunity": opp, "still_valid": True}

    return asyncio.run(_check())


@celery_app.task(name="app.tasks.arbitrage_scanner.execute_arbitrage")
def execute_arbitrage(opportunity_id: str, position_size: float):
    """Execute an arbitrage trade (placeholder for actual trading)."""
    logger.info(f"Executing arbitrage: {opportunity_id} with size {position_size}")

    # This would integrate with exchange APIs for actual trading
    # For now, just log the intention

    return {
        "status": "not_implemented",
        "opportunity_id": opportunity_id,
        "position_size": position_size,
        "message": "Trading integration coming soon",
    }
