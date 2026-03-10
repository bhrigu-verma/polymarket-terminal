"""
Phase 3 test: Arbitrage Scanner end-to-end
Tests both cross-exchange and vacuum detection
"""
import asyncio
from loguru import logger
from app.services.exchanges.polymarket import polymarket_client
from app.services.exchanges.kalshi import kalshi_client
from app.services.arbitrage.scanner import arb_scanner


async def test_phase3():
    logger.info("=" * 80)
    logger.info("PHASE 3 TEST: Arbitrage & Vacuum Detection")
    logger.info("=" * 80)

    # Step 1: Test Polymarket API connectivity
    logger.info("\n[STEP 1] Fetching markets from Polymarket...")
    poly_markets = await polymarket_client.get_markets(limit=20)
    logger.info(f"Polymarket returned {len(poly_markets)} markets")
    if poly_markets:
        for m in poly_markets[:3]:
            logger.info(
                f"  {m['question'][:60]} | YES: {m.get('yes_price')} | "
                f"VOL: ${m.get('volume_24h', 0):,.0f}"
            )
    else:
        logger.warning("Polymarket returned 0 markets — API might be rate-limited")

    # Step 2: Test Kalshi API connectivity
    logger.info("\n[STEP 2] Fetching markets from Kalshi...")
    kalshi_markets = await kalshi_client.get_markets(limit=20)
    logger.info(f"Kalshi returned {len(kalshi_markets)} markets")
    if kalshi_markets:
        for m in kalshi_markets[:3]:
            logger.info(
                f"  {m['question'][:60]} | YES: {m.get('yes_price')}"
            )
    else:
        logger.warning("Kalshi returned 0 markets — API key may be required")

    # Step 3: Run full arbitrage scan
    logger.info("\n[STEP 3] Running full arbitrage scan...")
    opportunities = await arb_scanner.scan_once()

    if opportunities:
        logger.success(f"\nFound {len(opportunities)} arbitrage opportunities!")
        for opp in opportunities:
            logger.info(f"  Type: {opp['type']}")
            logger.info(f"  Profit: {opp['expected_profit_pct']:.2f}%")
            if opp["type"] == "CROSS_EXCHANGE":
                logger.info(f"  Market: {opp.get('market_question', 'N/A')[:60]}")
                logger.info(f"  Buy on {opp['buy_exchange']} @ {opp['buy_price']}")
                logger.info(f"  Sell on {opp['sell_exchange']} @ {opp['sell_price']}")
            elif opp["type"] == "IMPLICATION_GAP":
                logger.info(f"  {opp['description'][:80]}")
                logger.info(f"  Gap: {opp['gap']}")
            logger.info("  ---")
    else:
        logger.warning("No profitable opportunities found (this is expected if markets are efficient)")

    # Step 4: Verify API response format
    logger.info("\n[STEP 4] Verifying API response format...")
    api_response = arb_scanner.get_active_opportunities()
    logger.info(f"  scan_count: {api_response['scan_count']}")
    logger.info(f"  last_scan: {api_response['last_scan']}")
    logger.info(f"  opportunities count: {len(api_response['opportunities'])}")

    # Cleanup
    await polymarket_client.close()
    await kalshi_client.close()

    logger.info("\n" + "=" * 80)
    logger.success("PHASE 3 TEST COMPLETE")
    logger.info("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_phase3())
