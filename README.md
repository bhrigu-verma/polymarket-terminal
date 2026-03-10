# Polymarket Terminal

A professional Bloomberg-style terminal for prediction markets. Real-time data aggregation, AI-powered arbitrage detection, whale tracking, and advanced analytics for Polymarket and Kalshi.

## Features

### Core Features
- **Multi-Exchange Support**: Aggregates data from Polymarket and Kalshi
- **Real-Time Dashboard**: Live market data with WebSocket updates
- **Portfolio Tracking**: Track positions and P&L across exchanges
- **Custom Alerts**: Price, volume, whale, and arbitrage alerts

### Money-Making Tools
- **Arbitrage Scanner**: Detect cross-exchange price discrepancies (<100ms latency)
- **Bonding Strategy**: High-probability fixed-odds trading (>95% probability markets)
- **News Intelligence System**: Real-time news aggregation from 50+ sources, AI-powered market mapping, and instant trade signals.
- **Whale Tracking**: Monitor high-value wallets and copy-trade successful whales.
### Technical
- **AI-Powered**: Local Ollama integration for sentiment analysis
- **Background Tasks**: Celery-based scanning and alert processing
- **Professional UI**: Bloomberg-style black theme with smooth animations

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15 with pgvector
- **Cache**: Redis 7 Stack
- **Tasks**: Celery
- **AI**: Ollama (local) + optional OpenAI/Anthropic

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **UI**: Tailwind CSS + shadcn/ui
- **Charts**: TradingView Lightweight Charts
- **State**: Zustand + React Query

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Python 3.11+
- Node.js 18+

### Quick Start

1. Clone the repository:
```bash
git clone https://github.com/yourusername/polymarket-terminal.git
cd polymarket-terminal
```

2. Copy environment template:
```bash
cp .env.example .env
```

3. Update `.env` with your credentials:
```
POSTGRES_PASSWORD=your_secure_password
JWT_SECRET=your_jwt_secret
POLYMARKET_API_KEY=your_polymarket_key
KALSHI_API_KEY=your_kalshi_key
TELEGRAM_BOT_TOKEN=your_telegram_token
TELEGRAM_CHAT_ID=your_chat_id
```

4. Start with Docker:
```bash
docker-compose up -d
```

5. Access the application:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Development Mode

Backend:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

### Markets
- `GET /api/v1/markets` - List all markets
- `GET /api/v1/markets/{id}` - Market details
- `GET /api/v1/markets/search?q=...` - Search markets
- `GET /api/v1/markets/trending` - Trending markets

### Portfolio
- `GET /api/v1/portfolio/positions` - User positions
- `GET /api/v1/portfolio/pnl` - P&L summary
- `GET /api/v1/portfolio/trades` - Trade history

### Arbitrage
- `GET /api/v1/arbitrage/opportunities` - Current opportunities

### Whales
- `GET /api/v1/whales/activity` - Recent whale activity
- `GET /api/v1/whales/signals` - Trading signals

### Alerts
- `GET /api/v1/alerts` - User alerts
- `POST /api/v1/alerts` - Create alert
- `DELETE /api/v1/alerts/{id}` - Delete alert

## Architecture

```
polymarket-terminal/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # API routes
│   │   ├── core/              # Config, DB, Cache, Security
│   │   ├── models/            # SQLAlchemy models
│   │   ├── services/          # Business logic
│   │   │   ├── ai/            # AI services
│   │   │   ├── exchanges/      # Exchange clients
│   │   │   └── notifications/ # Telegram/Discord
│   │   └── tasks/            # Celery tasks
│   └── tests/
├── frontend/
│   └── src/
│       ├── app/               # Next.js pages
│       ├── components/         # React components
│       ├── hooks/             # Custom hooks
│       ├── lib/               # Utilities
│       └── stores/            # Zustand stores
├── docker-compose.yml
└── nginx.conf
```

## Background Tasks

The application runs several background tasks:

| Task | Schedule | Description |
|------|----------|-------------|
| Market Scanner | 30s | Fetch market data |
| Arbitrage Scanner | 10s | Find opportunities |
| Whale Scanner | 1m | Detect whale activity |
| Alert Processor | 30s | Check alert conditions |

## Testing

Run backend tests:
```bash
cd backend
pytest --cov=app tests/
```

Run with coverage:
```bash
pytest --cov=app --cov-report=html
```

## Deployment

### Production

1. Update `docker-compose.yml` with production settings
2. Set `ENVIRONMENT=production` in `.env`
3. Configure SSL/TLS
4. Set up monitoring (Prometheus + Grafana)

### Docker Stack
```bash
docker-compose -f docker-compose.yml up -d --build
```

## License

MIT License - see LICENSE for details.

## Support

- Documentation: http://localhost:8000/docs
- Issues: https://github.com/yourusername/polymarket-terminal/issues
