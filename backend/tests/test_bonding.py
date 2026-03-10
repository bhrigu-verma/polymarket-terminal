"""
Tests for bonding strategy service.
"""
import pytest
from datetime import datetime, timedelta
from app.services.ai.bonding_strategy import BondingStrategy, BondingOpportunity


class TestBondingStrategy:
    """Test cases for BondingStrategy."""

    def test_analyze_market_high_probability(self):
        """Test analysis of high probability market."""
        strategy = BondingStrategy(min_probability=0.95)

        future_date = datetime.utcnow() + timedelta(days=30)

        market = {
            "id": "market_1",
            "question": "Test Market",
            "yes_price": 0.96,
            "liquidity": 100000,
            "end_date": future_date.isoformat(),
        }

        opp = strategy._analyze_market(market)

        assert opp is not None
        assert opp.probability == 0.96
        assert opp.gross_return_pct > 0

    def test_analyze_market_low_probability(self):
        """Test analysis of low probability market (no opportunity)."""
        strategy = BondingStrategy(min_probability=0.95)

        future_date = datetime.utcnow() + timedelta(days=30)

        market = {
            "id": "market_1",
            "question": "Test Market",
            "yes_price": 0.50,  # Not high enough probability
            "liquidity": 100000,
            "end_date": future_date.isoformat(),
        }

        opp = strategy._analyze_market(market)

        assert opp is None

    def test_analyze_market_expired(self):
        """Test analysis of expired market."""
        strategy = BondingStrategy(min_probability=0.95)

        past_date = datetime.utcnow() - timedelta(days=1)

        market = {
            "id": "market_1",
            "question": "Test Market",
            "yes_price": 0.96,
            "liquidity": 100000,
            "end_date": past_date.isoformat(),
        }

        opp = strategy._analyze_market(market)

        assert opp is None

    def test_calculate_risk_low(self):
        """Test risk calculation for low risk."""
        strategy = BondingStrategy()

        # High probability + more time = low risk
        risk = strategy._calculate_risk(0.98, 30)
        assert risk == "low"

    def test_calculate_risk_medium(self):
        """Test risk calculation for medium risk."""
        strategy = BondingStrategy()

        # Medium probability
        risk = strategy._calculate_risk(0.92, 30)
        assert risk == "medium"

    def test_calculate_risk_high(self):
        """Test risk calculation for high risk."""
        strategy = BondingStrategy()

        # Low probability
        risk = strategy._calculate_risk(0.80, 30)
        assert risk == "high"


class TestBondingOpportunity:
    """Test cases for BondingOpportunity."""

    def test_opportunity_creation(self):
        """Test creating a bonding opportunity."""
        future_date = datetime.utcnow() + timedelta(days=30)

        opp = BondingOpportunity(
            id="bond_1",
            market_id="market_1",
            market_name="Test Market",
            platform="polymarket",
            probability=0.96,
            current_price=0.96,
            cost=0.04,
            days_to_resolution=30,
            gross_return_pct=4.17,
            net_return_pct=4.17,
            annualized_return_pct=50.0,
            risk_level="low",
            max_investment=10000,
            timestamp=datetime.utcnow(),
        )

        assert opp.probability == 0.96
        assert opp.risk_level == "low"
        assert opp.days_to_resolution == 30


class TestBondingStrategyPositionSizing:
    """Test position sizing calculations."""

    def test_calculate_position_size(self):
        """Test position size calculation."""
        strategy = BondingStrategy()

        future_date = datetime.utcnow() + timedelta(days=30)

        opportunity = BondingOpportunity(
            id="bond_1",
            market_id="market_1",
            market_name="Test Market",
            platform="polymarket",
            probability=0.96,
            current_price=0.96,
            cost=0.04,
            days_to_resolution=30,
            gross_return_pct=4.17,
            net_return_pct=4.17,
            annualized_return_pct=50.0,
            risk_level="low",
            max_investment=10000,
            timestamp=datetime.utcnow(),
        )

        result = strategy.calculate_position_size(opportunity, total_capital=100000)

        assert "position_size" in result
        assert "kelly_fraction" in result
        assert "expected_return" in result

    def test_position_size_capped_by_max(self):
        """Test that position size is capped by max investment."""
        strategy = BondingStrategy()

        future_date = datetime.utcnow() + timedelta(days=30)

        # Very high probability = high Kelly
        opportunity = BondingOpportunity(
            id="bond_1",
            market_id="market_1",
            market_name="Test Market",
            platform="polymarket",
            probability=0.99,
            current_price=0.99,
            cost=0.01,
            days_to_resolution=30,
            gross_return_pct=1.01,
            net_return_pct=1.01,
            annualized_return_pct=12.0,
            risk_level="low",
            max_investment=1000,  # Low max
            timestamp=datetime.utcnow(),
        )

        result = strategy.calculate_position_size(opportunity, total_capital=100000)

        # Should be capped at max_investment
        assert result["position_size"] <= opportunity.max_investment
