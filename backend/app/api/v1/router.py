"""
API router for version 1 endpoints.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    markets,
    alerts,
    portfolio,
    arbitrage,
    whales,
    ai_analysis,
    websocket,
    users,
    news,
    alpha_news,
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(markets.router, prefix="/markets", tags=["markets"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(portfolio.router, prefix="/portfolio", tags=["portfolio"])
api_router.include_router(arbitrage.router, prefix="/arbitrage", tags=["arbitrage"])
api_router.include_router(whales.router, prefix="/whales", tags=["whales"])
api_router.include_router(ai_analysis.router, prefix="/ai", tags=["ai"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(news.router, prefix="/news", tags=["news"])
api_router.include_router(alpha_news.router, prefix="/alpha", tags=["alphaterminal"])
api_router.include_router(websocket.router, tags=["websocket"])
