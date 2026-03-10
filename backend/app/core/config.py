"""
Core configuration module for Polymarket Terminal.

This module handles all application settings using pydantic-settings.
"""
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    database_url: str = Field(
        default="postgresql://polymarket:polymarket_secure_pass_2024@localhost:5432/polymarket_terminal",
        description="PostgreSQL database URL"
    )
    postgres_user: str = Field(default="polymarket", description="PostgreSQL user")
    postgres_password: str = Field(default="polymarket_secure_pass_2024", description="PostgreSQL password")
    postgres_db: str = Field(default="polymarket_terminal", description="PostgreSQL database name")
    postgres_host: str = Field(default="localhost", description="PostgreSQL host")
    postgres_port: int = Field(default=5432, description="PostgreSQL port")

    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL"
    )

    # Polymarket API
    polymarket_api_key: Optional[str] = Field(default=None, description="Polymarket API key")
    polymarket_private_key: Optional[str] = Field(default=None, description="Polymarket private key")
    polymarket_api_url: str = Field(
        default="https://clob.polymarket.com",
        description="Polymarket API base URL"
    )
    polymarket_wss_url: str = Field(
        default="wss://ws-subscriptions-clob.polymarket.com/ws",
        description="Polymarket WebSocket URL"
    )

    # Kalshi API
    kalshi_api_key: Optional[str] = Field(default=None, description="Kalshi API key")
    kalshi_api_secret: Optional[str] = Field(default=None, description="Kalshi API secret")
    kalshi_api_url: str = Field(
        default="https://api.elections.kalshi.com/trade-api/v2",
        description="Kalshi API base URL"
    )

    # AI Services
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    ollama_url: str = Field(
        default="http://localhost:11434",
        description="Ollama server URL"
    )

    # Notifications
    telegram_bot_token: Optional[str] = Field(default=None, description="Telegram bot token")
    telegram_chat_id: Optional[str] = Field(default=None, description="Telegram chat ID")
    discord_webhook_url: Optional[str] = Field(default=None, description="Discord webhook URL")

    # Security
    jwt_secret: str = Field(
        default="your-super-secret-jwt-key-change-in-production",
        description="JWT secret key"
    )
    jwt_algorithm: str = Field(default="HS256", description="JWT algorithm")
    jwt_expiration_minutes: int = Field(default=60 * 24 * 7, description="JWT token expiration")
    encryption_key: str = Field(
        default="your-32-character-encryption-key",
        description="Encryption key for sensitive data"
    )

    # Application
    environment: str = Field(default="development", description="Environment (development/staging/production)")
    debug: bool = Field(default=True, description="Debug mode")
    app_name: str = Field(default="Polymarket Terminal", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")

    # API Settings
    api_prefix: str = Field(default="/api/v1", description="API prefix")
    api_rate_limit_free: int = Field(default=100, description="Free tier rate limit per minute")
    api_rate_limit_pro: int = Field(default=10000, description="Pro tier rate limit per minute")

    # Cache Settings
    cache_ttl_seconds: int = Field(default=60, description="Cache TTL in seconds")
    market_cache_ttl_seconds: int = Field(default=5, description="Market data cache TTL")
    portfolio_cache_ttl_seconds: int = Field(default=30, description="Portfolio cache TTL")

    # Polling Settings
    poll_interval_seconds: int = Field(default=10, description="Market data polling interval")
    arbitrage_scan_interval_seconds: int = Field(default=5, description="Arbitrage scan interval")
    whale_scan_interval_seconds: int = Field(default=30, description="Whale scan interval")

    # Trading Settings
    min_arbitrage_profit_pct: float = Field(
        default=2.2,
        description="Minimum arbitrage profit percentage"
    )
    whale_threshold_usd: float = Field(
        default=50000,
        description="Whale detection threshold in USD"
    )
    large_order_threshold_usd: float = Field(
        default=10000,
        description="Large order threshold in USD"
    )
    bonding_min_probability: float = Field(
        default=0.95,
        description="Minimum probability for bonding strategy"
    )

    # Fee Settings
    polymarket_fee_pct: float = Field(default=2.0, description="Polymarket fee percentage")
    kalshi_fee_pct: float = Field(default=0.0, description="Kalshi fee percentage")

    # CORS
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:8000"],
        description="Allowed CORS origins"
    )

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment.lower() == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.environment.lower() == "development"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
