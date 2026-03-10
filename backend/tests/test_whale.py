"""
Tests for whale tracker service.
"""
import pytest
from app.services.ai.whale_tracker import WhaleTracker, WhaleActivity, WhaleSignal


class TestWhaleTracker:
    """Test cases for WhaleTracker."""

    def test_detect_whale_trades(self):
        """Test whale trade detection."""
        tracker = WhaleTracker(large_order_threshold_usd=10000)

        market = {
            "id": "market_1",
            "question": "Test Market",
        }

        trades = [
            {
                "trader": "0x1234",
                "size": 100,
                "price": 150,  # $15,000 total - whale trade
                "side": "buy",
                "outcome": "yes",
            },
            {
                "trader": "0x5678",
                "size": 10,
                "price": 150,  # $1,500 - not a whale
                "side": "buy",
                "outcome": "yes",
            },
        ]

        activities = tracker._detect_whale_trades(market, trades)

        # Should detect only one whale trade
        assert len(activities) == 1
        assert activities[0].wallet_address == "0x1234"

    def test_calculate_sentiment_buy(self):
        """Test sentiment calculation for buy orders."""
        tracker = WhaleTracker()

        # Positive price impact + buy = bullish
        sentiment = tracker._calculate_sentiment(0.1, "buy")
        assert sentiment > 0.5  # Should be bullish

    def test_calculate_sentiment_sell(self):
        """Test sentiment calculation for sell orders."""
        tracker = WhaleTracker()

        # Negative price impact + sell = bearish
        sentiment = tracker._calculate_sentiment(-0.1, "sell")
        assert sentiment < 0.5  # Should be bearish

    def test_generate_signals_buy_yes(self):
        """Test signal generation for whale buying YES."""
        tracker = WhaleTracker()

        market = {"id": "market_1", "question": "Test Market"}

        # Create whale activities - buying YES
        activities = [
            WhaleActivity(
                id="1",
                wallet_address="0x1234",
                whale_alias="TestWhale",
                market_id="market_1",
                market_name="Test Market",
                action="buy_yes",
                shares=100,
                price=0.70,
                total_value=70000,
                estimated_win_rate=0.90,
                sentiment_score=0.8,
                is_known_whale=True,
                timestamp=None,
            )
        ]

        signals = tracker._generate_signals(market, activities)

        # Should generate a signal with high win rate
        assert len(signals) >= 1
        assert signals[0].action == "buy_yes"


class TestWhaleSignal:
    """Test cases for WhaleSignal."""

    def test_signal_creation(self):
        """Test creating a whale signal."""
        from datetime import datetime

        signal = WhaleSignal(
            id="signal_1",
            whale_address="0x1234",
            whale_alias="TestWhale",
            market_id="market_1",
            market_name="Test Market",
            action="buy_yes",
            confidence=0.85,
            reason="Whales buying YES (90% avg win rate)",
            estimated_win_rate=0.90,
            timestamp=datetime.utcnow(),
        )

        assert signal.whale_address == "0x1234"
        assert signal.action == "buy_yes"
        assert signal.confidence == 0.85


class TestWhaleTrackerSerialization:
    """Test serialization of whale tracker data."""

    def test_to_dict(self):
        """Test converting signal to dictionary."""
        from datetime import datetime

        tracker = WhaleTracker()
        signal = WhaleSignal(
            id="signal_1",
            whale_address="0x1234",
            whale_alias="TestWhale",
            market_id="market_1",
            market_name="Test Market",
            action="buy_yes",
            confidence=0.85,
            reason="Test reason",
            estimated_win_rate=0.90,
            timestamp=datetime.utcnow(),
        )

        result = tracker.to_dict(signal)

        assert result["id"] == "signal_1"
        assert result["whale_address"] == "0x1234"
        assert result["confidence"] == 0.85
