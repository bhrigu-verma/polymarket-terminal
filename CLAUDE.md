# Claude Code Instructions for Polymarket Terminal

## Project Overview
Professional Bloomberg-style terminal for Polymarket and Kalshi prediction markets.
Focus: Low-latency, money-making tool for arbitrage, whale tracking, and automated trading.

## Build Philosophy
- Production-ready code (not a toy project)
- Performance-first architecture (<50ms API, <100ms WebSocket)
- Professional UI/UX (Bloomberg quality)
- Security by design
- Real money-making features

## Technology Stack

### Backend
- **Framework:** FastAPI (async, Python 3.11+)
- **Database:** PostgreSQL 15 with pgvector extension
- **Cache:** Redis 7 Stack
- **WebSocket:** uvicorn with websockets
- **Task Queue:** Celery with Redis backend
- **HTTP Client:** httpx (async) + aiohttp

### Frontend
- **Framework:** Next.js 14 (App Router) + React 18
- **Language:** TypeScript (strict mode)
- **UI:** shadcn/ui + Tailwind CSS
- **Charts:** TradingView Lightweight Charts + Recharts
- **State:** Zustand + React Query (TanStack Query)
- **Real-time:** Socket.io-client
- **Grid:** AG Grid (enterprise-grade)

### AI/ML
- **Local:** Ollama with Llama 3.1
- **Cloud:** OpenAI/Anthropic (optional)
- **Embeddings:** sentence-transformers
- **Vector Search:** pgvector
- **Sentiment:** FinBERT

## Environment Variables Required

```
POLYMARKET_API_KEY=
POLYMARKET_PRIVATE_KEY=
KALSHI_API_KEY=
KALSHI_API_SECRET=
DATABASE_URL=postgresql://user:pass@localhost:5432/polymarket_terminal
POSTGRES_USER=polymarket
POSTGRES_PASSWORD=
POSTGRES_DB=polymarket_terminal
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=            # Optional
ANTHROPIC_API_KEY=         # Optional
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
DISCORD_WEBHOOK_URL=       # Optional
JWT_SECRET=
ENCRYPTION_KEY=
ENVIRONMENT=development
DEBUG=true
```

## 24-Hour Build Plan

### PHASE 1: Foundation (Hours 1-3)

**TODO 1.1: Project Setup**
- Create directory structure (shown above)
- Initialize git repository
- Create .gitignore (exclude .env, __pycache__, node_modules, etc.)
- Create .env file from user-provided variables

**TODO 1.2: Docker Infrastructure**
Create docker-compose.yml with:
- PostgreSQL 15 with pgvector
- Redis 7 Stack
- Backend FastAPI container
- Frontend Next.js container
- Ollama container
- Nginx reverse proxy

**TODO 1.3: Database Setup**
- Create SQLAlchemy models (Users, Markets, Positions, Trades, Alerts, WhaleActivity, ArbitrageOpportunities)
- Create Alembic migrations
- Initialize database with pgvector extension

### PHASE 2: Backend Core (Hours 4-7)

**TODO 2.1: FastAPI Setup**
- Create main.py with CORS, health check
- Create core/config.py with settings
- Create core/db.py with database connection
- Create core/cache.py with Redis connection

**TODO 2.2: Exchange Integration**
- Implement services/exchanges/polymarket.py (CLOB API, WebSocket, orderbook, trades)
- Implement services/exchanges/kalshi.py (REST API, market data)
- Create base exchange interface

**TODO 2.3: API Endpoints**
- Markets API (GET /markets, /markets/{id}, /markets/{id}/orderbook)
- Portfolio API (GET /portfolio/positions, /portfolio/pnl)
- Arbitrage API (GET /arbitrage/opportunities)
- Alerts API (CRUD operations)
- Whale API (GET /whales/activity, /whales/top-holders)
- WebSocket API (WS /ws/markets, /ws/portfolio, /ws/whales)

### PHASE 3: AI & Analytics (Hours 8-10)

**TODO 3.1: Arbitrage Detector**
- Implement services/ai/arbitrage_detector.py
- Calculate arbitrage spread: 1.00 - (YES_platform1 + NO_platform2) - fees
- Filter profitable opportunities (>2.2% spread)
- Real-time detection (<100ms latency)

**TODO 3.2: Whale Tracker**
- Implement services/ai/whale_tracker.py
- Track wallets with >$50K volume
- Detect large orders (>$10K)
- Calculate win rates
- Generate copy-trading signals

**TODO 3.3: Sentiment Analysis**
- Implement services/ai/sentiment_analyzer.py
- News aggregation (NewsAPI, Twitter/X)
- FinBERT sentiment scoring
- Event extraction

### PHASE 4: Professional Frontend (Hours 11-14)

**TODO 4.1: Next.js Setup**
- Initialize Next.js 14 with TypeScript
- Install dependencies (shadcn/ui, TradingView charts, AG Grid, Zustand, React Query)
- Configure Tailwind CSS (black theme, professional colors)
- Set up layout (Sidebar, TopBar)

**TODO 4.2: Core Components**
- Create components/layout/Sidebar.tsx (navigation)
- Create components/layout/TopBar.tsx (search, notifications)
- Create components/market/MarketGrid.tsx (AG Grid with real-time updates)
- Create components/charts/TradingViewChart.tsx (professional charts)

**TODO 4.3: Feature Pages**
- Create app/markets/page.tsx (market overview)
- Create app/arbitrage/page.tsx (arbitrage opportunities)
- Create app/whales/page.tsx (whale tracking)
- Create app/portfolio/page.tsx (portfolio management)
- Create app/alerts/page.tsx (alert management)

**TODO 4.4: Real-time Integration**
- Implement lib/websocket.ts (Socket.io client)
- Implement hooks/useMarkets.ts (real-time market data)
- Implement hooks/useWebSocket.ts (WebSocket connection)
- Connect all components to WebSocket feeds

### PHASE 5: Advanced Features (Hours 15-18)

**TODO 5.1: Bonding Strategy**
- Create services/ai/bonding_strategy.py
- Detect >95% probability markets
- Calculate annualized returns
- Auto-compound option
- Risk limits

**TODO 5.2: Advanced Charts**
- Add technical indicators (MA, RSI, Bollinger Bands)
- Add volume overlay
- Add depth chart
- Add market comparison view

**TODO 5.3: Alert System**
- Implement alert conditions (price, volume, arbitrage, whale)
- Integrate Telegram notifications
- Integrate Discord webhooks
- In-app notification center

### PHASE 6: Polish & Testing (Hours 19-21)

**TODO 6.1: Performance Optimization**
- Frontend: code splitting, lazy loading, virtualization
- Backend: database indexes, query optimization, caching
- WebSocket: message batching, compression

**TODO 6.2: Security**
- JWT authentication
- Rate limiting (100/min free, 10K/min Pro)
- Input validation (Pydantic)
- Encryption for sensitive data

**TODO 6.3: Testing**
- Backend tests (pytest, >80% coverage)
- Frontend component tests
- E2E tests (Playwright)
- Load testing

**TODO 6.4: Documentation**
- API documentation (OpenAPI/Swagger)
- README.md with setup instructions
- Inline code comments

### PHASE 7: Deployment (Hours 22-24)

**TODO 7.1: Production Config**
- Create docker-compose.prod.yml
- Create nginx.conf
- SSL/TLS setup

**TODO 7.2: Monitoring**
- Set up Prometheus metrics
- Create Grafana dashboards
- Configure logging (Loguru)

**TODO 7.3: Final Testing**
- End-to-end user flow testing
- Performance benchmarking
- Security audit

## Code Quality Standards

### Python
- Type hints on all functions
- Docstrings (Google style)
- Black formatting
- pylint/flake8 compliant
- pytest tests with >80% coverage

### TypeScript
- Strict mode enabled
- ESLint + Prettier
- JSDoc comments
- React Testing Library tests

### Performance Targets
- API latency: <50ms (p95)
- WebSocket latency: <100ms
- Page load: <2s
- Database queries: <10ms (indexed)

### Security Requirements
- JWT authentication
- Rate limiting
- Input validation
- HTTPS only
- Encrypted secrets

## Money-Making Features Priority

1. **Arbitrage Scanner (HIGHEST)**
   - Target: Identify $40M+ opportunities annually
   - <100ms detection latency
   - Fee-adjusted profit calculations
   - Auto-execution option

2. **Bonding Strategy (HIGH)**
   - Target: 1800% annualized returns
   - >95% probability markets
   - Auto-compound
   - Risk management

3. **Whale Tracking (MEDIUM)**
   - Follow 96%+ win rate traders
   - Copy-trading signals
   - Large order detection

## UI/UX Standards

### Design System
- **Colors:** Black theme (#0a0a0a bg, #0066cc accent)
- **Typography:** Inter (UI), JetBrains Mono (numbers)
- **Spacing:** 8px grid system
- **Components:** shadcn/ui base

### Layout
- Multi-panel Bloomberg-style
- Resizable panels
- Command palette (Cmd+K)
- Keyboard shortcuts

### Performance
- 60fps animations
- Smooth scrolling
- Optimistic UI updates
- <100ms interaction response

## Success Criteria

✅ Environment variables configured
✅ Docker containers running
✅ Exchange APIs connected (Polymarket + Kalshi)
✅ WebSocket real-time updates (<100ms)
✅ Arbitrage scanner detecting opportunities
✅ Whale tracking working
✅ Portfolio tracking with PnL
✅ Alert system functional
✅ Professional UI deployed
✅ Tests passing (>80% coverage)
✅ Performance benchmarks met (<50ms API, <2s page load)

## Remember

This is a PRODUCTION tool for making REAL MONEY. Every feature must be:
- Polished and professional
- Thoroughly tested
- Performant (low latency critical)
- Secure (handle real funds)
- Well-documented

NO SHORTCUTS. Build with excellence.
