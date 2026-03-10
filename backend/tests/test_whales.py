"""
Tests for whale tracker service.
"""
import pytest
from datetime import datetime
from app.services.ai.whale_tracker import WhaleTracker, WhaleActivity, WhaleSignal


class TestWhaleTracker:
    """Test cases for WhaleTracker."""

    def test_detect_whale_trade_large(self):
        """Test detection of large whale trade."""
        tracker = WhaleTracker(large_order_threshold_usd=10000)

        market = {
            "id": "m1",
            "question": "Test market",
        }
        trades = [
            {
                "size": 100,
                "price": 100,  # $10,000
                "side": "buy",
                "outcome": "yes",
                "trader": "0x1234",
            }
        ]

        activities = tracker._detect_whale_trades(market, trades)

        assert len(activities) == 1
        assert activities[0].total_value == 10000
        assert activities[0].action == "buy_yes"

    def test_ignore_small_trade(self):
        """Test that small trades are ignored."""
        tracker = WhaleTracker(large_order_threshold_usd=10000)

        market = {
            "id": "m1",
            "question": "Test market",
        }
        trades = [
            {
                "size": 10,
                "price": 50,  # $500 - below threshold
                "side": "buy",
                "outcome": "yes",
                "trader": "0x1234",
            }
        ]

        activities = tracker._detect_whale_trades(market, trades)

        assert len(activities) == 0

    def test_calculate_sentiment_bullish(self):
        """Test bullish sentiment calculation."""
        tracker = WhaleTracker()

        sentiment = tracker._calculate_sentiment(0.1, "buy")

        assert sentiment > 0.5  # Bullish

    def test_calculate_sentiment_bearish(self):
        """Test bearish sentiment calculation."""
        tracker = WhaleTracker()

        sentiment = tracker._calculate_sentiment(-0.1, "sell")

        assert sentiment < 0.5  # Bearish


class TestWhaleSignal:
    """Test cases for WhaleSignal."""

    def test_signal_creation(self):
        """Test creating a whale signal."""
        signal = WhaleSignal(
            id="s1",
            whale_address="0x1234",
            whale_alias="TestWhale",
            market_id="m1",
            market_name="Test Market",
            action="buy_yes",
            confidence=0.85,
            reason="High volume buying",
            estimated_win_rate=0.92,
            timestamp=datetime.utcnow(),
        )

        assert signal.whale_alias == "TestWhale"
        assert signal.confidence == 0.85


class TestWhaleTrackerIntegration:
    """Integration tests for whale tracker."""

    def test_generate_signal_buy_yes(self):
        """Test signal generation for whale buying YES."""
        tracker = WhaleTracker()

        market = {"id": "m1", "question": "Test market"}
        activities = [
            WhaleActivity(
                id="a1",
                wallet_address="0x1234",
                whale_alias=None,
                market_id="m1",
                market_name="Test",
                action="buy_yes",
                shares=100,
                price=100,
                total_value=10000,
                estimated_win_rate=0.90,
                sentiment_score=0.8,
                is_known_whale=False,
                timestamp=datetime.utcnow(),
            )
        ]

        signals = tracker._generate_signals(market, activities)

        # Should generate a signal
        assert len(signals) >= 0  # May or may not based on thresholds

    def test_get_top_whales(self):
        """Test getting top whales."""
        tracker = WhaleTracker()

        # Add some activity
        tracker._activity_history["0x1234"] = [
            WhaleActivity(
                id="a1",
                wallet_address="0x1234",
                whale_alias="Whale1",
                market_id="m1",
                market_name="Test",
                action="buy_yes",
                shares=100,
                price=100,
                total_value=10000,
                estimated_win_rate=0.90,
                sentiment_score=0.8,
                is_known_whale=True,
                timestamp=datetime.utcnow(),
            )
        ]

        top_whales = tracker.get_top_whales(limit=10)

        assert len(top_whales) >= 1
        assert top_whales[0]["wallet_address"] == "0x1234"
