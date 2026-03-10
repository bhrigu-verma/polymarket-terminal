"""
Phase 4 test: Whale Intelligence System
Tests holder fetching, whale scanning, and signal generation
"""
import asyncio
from loguru import logger
from app.services.exchanges.polymarket import polymarket_client
from app.services.whales.tracker import whale_tracker


async def test_phase4():
    logger.info("=" * 80)
    logger.info("PHASE 4 TEST: Whale Intelligence System")
    logger.info("=" * 80)

    # Step 1: Fetch markets
    logger.info("\n[STEP 1] Fetching top markets from Polymarket...")
    markets = await polymarket_client.get_markets(limit=50)
    logger.info(f"Got {len(markets)} markets")

    if not markets:
        logger.error("No markets fetched. Cannot test whale tracker.")
        return

    # Show top 5 by volume
    sorted_m = sorted(markets, key=lambda m: m.get("volume_24h", 0), reverse=True)
    for m in sorted_m[:5]:
        logger.info(f"  ${m.get('volume_24h', 0):>12,.0f} | {m['question'][:60]}")

    # Step 2: Test holder fetching on top market
    top_market = sorted_m[0]
    logger.info(f"\n[STEP 2] Fetching holders for: {top_market['question'][:60]}...")
    holders = await whale_tracker.fetch_top_holders(top_market.get("id", ""))
    logger.info(f"Got {len(holders)} holders")
    if holders:
        for h in holders[:3]:
            logger.info(f"  {h}")

    # Step 3: Full whale scan (top 5 markets)
    logger.info("\n[STEP 3] Running full whale scan (top 5 markets)...")
    result = await whale_tracker.scan_all_markets(markets, top_n=5)
    logger.info(f"Result: {result}")

    # Step 4: Generate signals
    logger.info("\n[STEP 4] Generating whale signals...")
    signals = whale_tracker.generate_signals()
    if signals:
        logger.success(f"Generated {len(signals)} signals:")
        for sig in signals[:3]:
            logger.info(
                f"  {sig['direction']} ({sig['confidence']}%) | "
                f" Whales: {sig['whale_count']} | Vol: ${sig['total_whale_volume']:,.0f} | "
                f"{sig['market_question'][:50]}"
            )
    else:
        logger.warning("No signals generated (may need more whale data)")

    # Step 5: Stats
    logger.info("\n[STEP 5] Whale Stats:")
    stats = whale_tracker.get_stats()
    for k, v in stats.items():
        logger.info(f"  {k}: {v}")

    # Cleanup
    await polymarket_client.close()
    await whale_tracker.close()

    logger.info("\n" + "=" * 80)
    logger.success("PHASE 4 TEST COMPLETE")
    logger.info("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_phase4())
