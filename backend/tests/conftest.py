"""
Pytest configuration and fixtures for backend tests.
"""
import pytest
import asyncio
from typing import AsyncGenerator

from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.main import app
from app.core.db import Base, get_db
from app.core.config import settings


# Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def test_db() -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        poolclass=NullPool,
        echo=False,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = create_async_engine(
        TEST_DATABASE_URL,
        poolclass=NullPool,
        echo=False,
    )

    async with AsyncSession(
        async_session, expire_on_commit=False
    ) as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture
async def client(test_db: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with overridden database."""

    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_market_data():
    """Sample market data for testing."""
    return {
        "id": "test-market-1",
        "platform": "polymarket",
        "question": "Will BTC reach $100K by 2025?",
        "yes_price": 0.72,
        "no_price": 0.28,
        "volume_24h": 1000000,
        "liquidity": 2000000,
        "status": "active",
    }


@pytest.fixture
def sample_arbitrage_opportunity():
    """Sample arbitrage opportunity for testing."""
    return {
        "id": "arb-1",
        "market_name": "BTC reaches $100K",
        "platform1": "polymarket",
        "platform2": "kalshi",
        "price1_yes": 0.72,
        "price2_no": 0.28,
        "total_cost": 1.00,
        "net_profit": 0.0,
        "profit_pct": 0.0,
        "fees_pct": 2.0,
        "max_position_size": 5000,
    }


@pytest.fixture
def sample_whale_signal():
    """Sample whale signal for testing."""
    return {
        "id": "signal-1",
        "whale_address": "0x1234...abcd",
        "whale_alias": "TestWhale",
        "market_id": "test-market-1",
        "market_name": "BTC reaches $100K",
        "action": "buy_yes",
        "confidence": 0.85,
        "reason": "High win rate whale buying",
        "estimated_win_rate": 0.92,
    }
