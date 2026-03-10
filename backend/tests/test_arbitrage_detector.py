"""
Unit tests for arbitrage detector service.
"""
import pytest
from datetime import datetime

from app.services.ai.arbitrage_detector import ArbitrageDetector, ArbitrageOpportunity


class TestArbitrageDetector:
    """Test cases for ArbitrageDetector."""

    def setup_method(self):
        """Set up test fixtures."""
        self.detector = ArbitrageDetector(min_profit_pct=2.0)

    def test_calculate_profitable_opportunity(self):
        """Test calculation of a profitable arbitrage opportunity."""
        pm_market = {
            "id": "pm1",
            "question": "Will BTC reach $100K?",
            "yes_price": 0.70,
            "liquidity": 100000,
        }
        k_market = {
            "id": "k1",
            "question": "Will BTC reach $100K?",
            "no_price": 0.28,
            "liquidity": 100000,
        }

        opp = self.detector._calculate_opportunity(pm_market, k_market)

        assert opp is not None
        assert opp.platform1 == "polymarket"
        assert opp.platform2 == "kalshi"
        assert opp.price1_yes == 0.70
        assert opp.price2_no == 0.28
        assert opp.total_cost == 0.98
        assert opp.gross_profit == 0.02
        assert opp.profit_pct > 2.0

    def test_no_opportunity_when_total_exceeds_one(self):
        """Test that no opportunity exists when YES + NO > 1."""
        pm_market = {
            "id": "pm1",
            "question": "Test market",
            "yes_price": 0.60,
            "liquidity": 100000,
        }
        k_market = {
            "id": "k1",
            "question": "Test market",
            "no_price": 0.50,
            "liquidity": 100000,
        }

        opp = self.detector._calculate_opportunity(pm_market, k_market)

        assert opp is None

    def test_keyword_extraction(self):
        """Test keyword extraction from text."""
        text = "Will BTC reach $100K by end of 2025?"
        keywords = self.detector._extract_keywords(text)

        assert "btc" in keywords
        assert "100k" in keywords or "100" in keywords
        assert "2025" in keywords
        # Common words should be excluded
        assert "will" not in keywords
        assert "the" not in keywords

    def test_market_matching(self):
        """Test market matching between exchanges."""
        pm_markets = [
            {"id": "pm1", "question": "Will BTC hit $100K?"},
            {"id": "pm2", "question": "Will Trump win election?"},
        ]
        k_markets = [
            {"id": "k1", "question": "BTC $100K by end of year"},
            {"id": "k2", "question": "Election winner 2024"},
        ]

        matches = self.detector._match_markets(pm_markets, k_markets)

        # Should match BTC markets
        assert len(matches) >= 1
        pm, k = matches[0]
        assert pm["id"] == "pm1"  # BTC market

    def test_opportunity_to_dict(self):
        """Test conversion of opportunity to dictionary."""
        opp = ArbitrageOpportunity(
            id="test_opp",
            market_name="Test Market",
            platform1="polymarket",
            platform2="kalshi",
            price1_yes=0.70,
            price2_no=0.28,
            total_cost=0.98,
            gross_profit=0.02,
            net_profit=0.018,
            profit_pct=1.84,
            fees_pct=2.0,
            fees_total=0.002,
            max_position_size=1000,
            timestamp=datetime.utcnow(),
        )

        result = self.detector.to_dict(opp)

        assert result["id"] == "test_opp"
        assert result["market_name"] == "Test Market"
        assert result["profit_pct"] == pytest.approx(1.84, rel=0.01)
        assert "potential_profit" in result
