# 📰 Tech Digest - AI-Powered News Aggregator

A daily news aggregation platform that uses AI (Claude) to fetch, analyze, summarize, and tag articles from RSS feeds across Cyber Security, AI, Cloud Engineering, and Cryptocurrency. Features include curated daily digests and AI-summarized cybersecurity newsletters.

![Tech Stack](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js_16-000000?style=flat&logo=next.js&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![Claude AI](https://img.shields.io/badge/Claude_AI-8B5CF6?style=flat&logo=anthropic&logoColor=white)

## ✨ Features

- **📡 RSS Feed Aggregation**: Automatically fetches articles from 20+ curated tech news sources
- **🤖 AI-Powered Analysis**: Uses Claude AI to generate summaries, tags, sentiment analysis, and relevance scores
- **📊 Daily Digest**: Curates the top 5 articles per category each day
- **📰 Newsletter Digest**: Fetches and summarizes the tl;dr sec cybersecurity newsletter with AI executive summaries
- **📅 Historical Archive**: Browse past digests by date
- **🎨 Modern UI**: Beautiful dark-themed card-based interface
- **🐳 Dockerized**: Easy deployment with Docker Compose
- **⏰ Automated Scheduling**: pg_cron-based scheduling for daily fetches

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          Docker Compose                             │
├────────────────┬────────────────┬────────────────┬──────────────────┤
│    Frontend    │    Backend     │  Supabase DB   │  Supabase Studio │
│   (Next.js)    │   (FastAPI)    │  (PostgreSQL)  │   (DB Web UI)    │
│   Port: 3000   │   Port: 8000   │   Port: 5432   │   Port: 3001     │
├────────────────┴────────────────┴────────────────┴──────────────────┤
│                   Cloudflare Tunnel (Optional)                      │
│                     External Access to Site                         │
└─────────────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Anthropic API key ([Get one here](https://console.anthropic.com/))

### Setup

1. **Clone and navigate to the project:**
   ```bash
   cd daily_news_app
   ```

2. **Create your environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Configure your `.env` file:**
   ```env
   ANTHROPIC_API_KEY=your_api_key_here
   POSTGRES_PASSWORD=your_db_password
   CF_TOKEN=your_cloudflare_tunnel_token  # Optional, for external access
   ```

4. **Start the services:**
   ```bash
   docker-compose up --build
   ```

5. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Supabase Studio: http://localhost:3001

### First Run

On first start, trigger an initial fetch by hand (see [Manual triggers](#manual-triggers)) or wait for the 12:00 UTC schedule. A fetch will:
1. Fetch articles from all configured RSS feeds
2. Process them with Claude AI for summaries and tags
3. Select the top 5 articles per category for today's digest

## 📁 Project Structure

```
daily_news_app/
├── docker-compose.yml      # Docker orchestration
├── .env.example            # Environment template
├── .env                    # Your environment variables
│
├── backend/                # FastAPI Backend
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py         # FastAPI application
│       ├── models.py       # SQLAlchemy models
│       ├── schemas.py      # Pydantic schemas
│       ├── database.py     # Database setup
│       ├── config.py       # Configuration & RSS sources
│       ├── rss_fetcher.py  # RSS fetching logic
│       └── ai_processor.py # Claude AI processing
│
├── frontend/               # Next.js Frontend
│   ├── Dockerfile
│   ├── package.json
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── globals.css
│   ├── components/
│   │   ├── ArticleCard.tsx
│   │   ├── CategorySection.tsx
│   │   ├── Header.tsx
│   │   ├── StatsPanel.tsx
│   │   ├── EmptyState.tsx
│   │   └── LoadingSkeleton.tsx
│   └── lib/
│       └── api.ts          # API client utilities
│
└── supabase/               # Database initialization
    └── init/
        ├── 00_create_user.sh    # Creates database user
        ├── 01_extensions.sql    # Enables pg_cron and pg_net
        └── 02_scheduler.sql     # Sets up daily cron jobs
```

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/digest` | GET | Get daily digest (optional `?target_date=YYYY-MM-DD`) |
| `/api/digest/dates` | GET | Get available archive dates |
| `/api/articles` | GET | List articles with filters |
| `/api/articles/{id}` | GET | Get single article |
| `/api/categories/{category}` | GET | Get articles by category |
| `/api/sources` | GET | List RSS sources |
| `/api/stats` | GET | Get aggregation statistics |
| `/api/fetch/trigger` | POST | Manually trigger fetch (needs `X-Admin-Token`; 404 when `ADMIN_TOKEN` is unset) |
| `/api/fetch/logs` | GET | Get fetch operation logs |
| `/api/newsletter/latest` | GET | Get latest tl;dr sec newsletter |
| `/api/newsletter/trigger` | POST | Fetch and process newsletter (needs `X-Admin-Token`; 404 when `ADMIN_TOKEN` is unset) |

## 🔄 Updates and checks

Renovate proposes package updates (`renovate.json`) and Dependabot the security fixes. An agent reads each one, merges what `.factory/risk.md` calls low risk, and undoes it when the site then fails. The rest waits for a person.

On a pull request the `Checks` workflow builds the production images, starts them against a throwaway database, and:

- runs the backend tests (`backend/tests`): the daily job from the feeds to the API, with a local stand-in for the feeds and Claude
- opens the digest and the newsletter in a browser (`frontend/e2e/site.mjs`)

The tests alone need no Docker, no API key and no database. They never use `DATABASE_URL`:

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest tests
```

A merge to `master` deploys. The deploy fails when the site does not answer afterwards.

## 📡 Configured RSS Sources

### Cyber Security
- The Hacker News
- Bleeping Computer
- Krebs on Security
- Dark Reading
- SecurityWeek

### Artificial Intelligence
- TechCrunch AI
- MIT Technology Review
- VentureBeat AI
- AI News
- The Verge AI

### Cloud Engineering
- AWS Blog
- Google Cloud Blog
- Azure Blog
- InfoQ Cloud
- The New Stack

### Cryptocurrency
- CoinTelegraph
- Decrypt
- Bitcoin Magazine
- CoinDesk
- The Block

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Your Claude API key | Yes |
| `POSTGRES_PASSWORD` | Database password | Yes |
| `CF_TOKEN` | Cloudflare Tunnel token for external access | No |
| `ARTICLES_PER_CATEGORY` | Articles to feature per category (default: 5) | No |

### Scheduler (pg_cron)

The application uses PostgreSQL's pg_cron extension for automated scheduling:

- **RSS Feed Fetch**: Runs daily at 12:00 UTC
- **Newsletter Fetch**: Runs daily at 12:05 UTC

The schedule runs inside the backend (APScheduler in `backend/app/main.py`), which calls the jobs directly. Only one run of each job happens at a time. `supabase/init/02_scheduler.sql` is a leftover pg_cron schedule for the local dev database; it POSTs to the trigger endpoints and gets a 404 unless `ADMIN_TOKEN` is set.

#### Manual triggers

Each run spends Claude API credits, so the trigger endpoints are locked down:
- The public site's `/api/*` proxy only forwards `GET`/`HEAD`, so a `POST` from the internet never reaches the backend.
- The backend only serves the triggers when `ADMIN_TOKEN` is set, and then requires it in an `X-Admin-Token` header. It's unset in production by default.

To run one by hand on the host, add `ADMIN_TOKEN=<random value>` to `/opt/bmosan-news/.env` and recreate the backend (`docker compose -f docker-compose.prod.yml up -d backend`). The deploy workflow rewrites `.env`, so the token lasts until the next deploy. Then:

```bash
curl -X POST -H "X-Admin-Token: $ADMIN_TOKEN" http://127.0.0.1:8000/api/fetch/trigger
```

### Logging

The backend writes one JSON object per line to stdout (`backend/app/logging_config.py`). The homelab collector on the host ships container logs to Splunk through Cribl. Each line carries an `event` name to search and route on:

| `event` | When | Splunk index |
|---------|------|--------------|
| `llm_call` | Every Claude API call: `operation`, `model`, `input_tokens`, `output_tokens`, `latency_ms`, `stop_reason`, `status` (`ok`/`error`) | `ai_agents` |
| `trigger_invoked`, `trigger_denied` | Every call to a trigger endpoint, with `client_ip` and `reason` (never the token) | `security` |
| `http_request` | Every API request except successful health checks: `method`, `path`, `status`, `duration_ms`, `client_ip` (from `CF-Connecting-IP`), `request_id` (Cloudflare ray ID) | `apps` |
| `job_started`, `job_completed`, `job_failed`, `job_skipped` | Scheduled and manual runs, with article counts and token totals | `apps` |
| `feed_fetched`, `feed_fetch_failed`, `article_*`, `newsletter_*` | Per-feed results and processing problems | `apps` |

Set `LOG_LEVEL=DEBUG` for more detail. Never log secrets, `DATABASE_URL`, or prompt and article text.

### Adding New RSS Sources

Edit `backend/app/config.py` and add sources to the `RSS_SOURCES` dictionary:

```python
RSS_SOURCES = {
    "cyber": [
        {
            "name": "New Source Name",
            "url": "https://example.com",
            "feed_url": "https://example.com/feed.xml"
        },
        # ... more sources
    ],
    # ... other categories
}
```

Sources are automatically synchronized to the database on backend startup.

## 🛠️ Development

### Running without Docker

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 🌐 Production

The application is live at: https://news.bmosan.com/

Deployed via GitHub Actions with automatic builds on push to main.

## 📝 License

MIT License - feel free to use this project for your own purposes.

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a PR.

---

Built with FastAPI, Next.js, PostgreSQL, and Claude AI
