"""
Market scanning background tasks.

Periodically fetches and updates market data from all exchanges.
"""
from loguru import logger

from app.tasks.celery_app import celery_app
from app.services.exchanges.polymarket import polymarket_client
from app.services.exchanges.kalshi import kalshi_client
from app.core.cache import cache
from app.core.db import AsyncSessionLocal
from app.models.market import Market


@celery_app.task(bind=True, name="app.tasks.market_scanner.scan_markets")
def scan_markets(self):
    """Scan all exchanges for market data."""
    import asyncio

    async def _scan():
        logger.info("Starting market scan...")

        all_markets = []

        # Fetch from Polymarket
        try:
            pm_markets = await polymarket_client.get_markets(limit=100)
            all_markets.extend(pm_markets)
            logger.info(f"Fetched {len(pm_markets)} Polymarket markets")
        except Exception as e:
            logger.error(f"Error fetching Polymarket markets: {e}")

        # Fetch from Kalshi
        try:
            k_markets = await kalshi_client.get_markets(limit=100)
            all_markets.extend(k_markets)
            logger.info(f"Fetched {len(k_markets)} Kalshi markets")
        except Exception as e:
            logger.error(f"Error fetching Kalshi markets: {e}")

        # Cache markets
        if all_markets:
            await cache.cache_markets_list(all_markets)
            logger.info(f"Cached {len(all_markets)} total markets")

        # Optionally save to database
        # await _save_markets(all_markets)

        return {
            "total_markets": len(all_markets),
            "polymarket": len(pm_markets) if 'pm_markets' in dir() else 0,
            "kalshi": len(k_markets) if 'k_markets' in dir() else 0,
        }

    return asyncio.run(_scan())


@celery_app.task(name="app.tasks.market_scanner.update_market")
def update_market(market_id: str, platform: str):
    """Update a specific market's data."""
    import asyncio

    async def _update():
        logger.info(f"Updating market {market_id} from {platform}")

        if platform == "polymarket":
            market_data = await polymarket_client.get_market(market_id)
        elif platform == "kalshi":
            market_data = await kalshi_client.get_market(market_id)
        else:
            return {"error": f"Unknown platform: {platform}"}

        if market_data:
            await cache.cache_market(market_id, market_data)

        return {"market_id": market_id, "updated": bool(market_data)}

    return asyncio.run(_update())


@celery_app.task(name="app.tasks.market_scanner.sync_orderbooks")
def sync_orderbooks(market_ids: list[str]):
    """Sync orderbook data for multiple markets."""
    import asyncio

    async def _sync():
        logger.info(f"Syncing orderbooks for {len(market_ids)} markets")

        results = []
        for market_id in market_ids:
            try:
                orderbook = await polymarket_client.get_orderbook(market_id)
                await cache.set(f"orderbook:{market_id}", orderbook, ttl=5)
                results.append({"market_id": market_id, "success": True})
            except Exception as e:
                logger.error(f"Error syncing orderbook for {market_id}: {e}")
                results.append({"market_id": market_id, "success": False, "error": str(e)})

        return {"results": results}

    return asyncio.run(_sync())
