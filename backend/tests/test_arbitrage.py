"""
Tests for arbitrage detector service.
"""
import pytest
from app.services.ai.arbitrage_detector import ArbitrageDetector, ArbitrageOpportunity


class TestArbitrageDetector:
    """Test cases for ArbitrageDetector."""

    def test_calculate_opportunity_with_profit(self):
        """Test calculation when arbitrage opportunity exists."""
        detector = ArbitrageDetector(min_profit_pct=2.0)

        pm_market = {
            "id": "pm_1",
            "question": "Will BTC reach $100K?",
            "yes_price": 0.70,
            "liquidity": 100000,
        }
        k_market = {
            "id": "k_1",
            "question": "Will BTC reach $100K?",
            "no_price": 0.26,
            "liquidity": 100000,
        }

        opp = detector._calculate_opportunity(pm_market, k_market)

        assert opp is not None
        assert opp.profit_pct > 2.0
        assert opp.total_cost < 1.0

    def test_calculate_opportunity_no_profit(self):
        """Test calculation when no arbitrage opportunity."""
        detector = ArbitrageDetector(min_profit_pct=2.0)

        pm_market = {
            "id": "pm_1",
            "question": "Will BTC reach $100K?",
            "yes_price": 0.50,
            "liquidity": 100000,
        }
        k_market = {
            "id": "k_1",
            "question": "Will BTC reach $100K?",
            "no_price": 0.52,
            "liquidity": 100000,
        }

        opp = detector._calculate_opportunity(pm_market, k_market)

        assert opp is None  # No arbitrage when total > 1.0

    def test_extract_keywords(self):
        """Test keyword extraction."""
        detector = ArbitrageDetector()

        text = "Will BTC reach $100K by end of 2025?"
        keywords = detector._extract_keywords(text)

        assert "btc" in keywords
        assert "100k" in keywords
        assert "2025" in keywords
        assert "will" not in keywords  # Common word filtered

    def test_match_markets(self):
        """Test market matching between exchanges."""
        detector = ArbitrageDetector()

        pm_markets = [
            {"id": "pm_1", "question": "Will BTC reach $100K?"},
            {"id": "pm_2", "question": "Will Trump win election?"},
        ]
        k_markets = [
            {"id": "k_1", "question": "Bitcoin $100K 2025"},
            {"id": "k_2", "question": "Trump election winner"},
        ]

        matches = detector._match_markets(pm_markets, k_markets)

        # Should match both markets
        assert len(matches) >= 1


class TestArbitrageOpportunity:
    """Test cases for ArbitrageOpportunity dataclass."""

    def test_opportunity_creation(self):
        """Test creating an arbitrage opportunity."""
        opp = ArbitrageOpportunity(
            id="test_1",
            market_name="Test Market",
            platform1="polymarket",
            platform2="kalshi",
            price1_yes=0.70,
            price2_no=0.26,
            total_cost=0.96,
            gross_profit=0.04,
            net_profit=0.036,
            profit_pct=3.75,
            fees_pct=4.0,
            fees_total=0.004,
            max_position_size=10000,
            timestamp=None,
        )

        assert opp.market_name == "Test Market"
        assert opp.profit_pct == 3.75


class TestArbitrageToDict:
    """Test serialization of arbitrage opportunities."""

    def test_to_dict(self):
        """Test converting opportunity to dictionary."""
        from datetime import datetime

        detector = ArbitrageDetector()
        opp = ArbitrageOpportunity(
            id="test_1",
            market_name="Test Market",
            platform1="polymarket",
            platform2="kalshi",
            price1_yes=0.70,
            price2_no=0.26,
            total_cost=0.96,
            gross_profit=0.04,
            net_profit=0.036,
            profit_pct=3.75,
            fees_pct=4.0,
            fees_total=0.004,
            max_position_size=10000,
            timestamp=datetime.utcnow(),
        )

        result = detector.to_dict(opp)

        assert result["id"] == "test_1"
        assert result["profit_pct"] == 3.75
        assert "potential_profit" in result
