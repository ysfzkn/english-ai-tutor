# English AI Tutor

AI-powered English Learning Assistant built with FastAPI, React, LangGraph, and Multi-Agent Architecture.

## Overview

A comprehensive English learning platform that provides personalized tutoring using AI agents for speaking, writing, reading, and listening skills. Features include:

- **Multi-Agent System**: Orchestrator, Tutor, and Assessment agents using LangGraph
- **Speaking Practice**: Real-time pronunciation analysis with Whisper API
- **Writing Workshop**: IELTS-style essay scoring and feedback
- **Vocabulary Builder**: Spaced repetition using SM-2 algorithm
- **Progress Tracking**: Detailed analytics and achievement system

## Tech Stack

### Backend
- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL with SQLAlchemy 2.0
- **Cache**: Redis for sessions and leaderboards
- **Queue**: Apache Kafka for event streaming
- **AI/ML**: LangGraph, LiteLLM, Azure OpenAI
- **Observability**: OpenTelemetry, Jaeger, Prometheus

### Frontend
- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS with custom design system
- **State**: Zustand + React Query
- **Animations**: Framer Motion

### Infrastructure
- **Containerization**: Docker with multi-stage builds
- **Storage**: MinIO (S3-compatible)
- **Monitoring**: Grafana dashboards

## Project Structure

```
english-ai-tutor/
├── backend/
│   ├── src/
│   │   ├── api/           # FastAPI routes and middleware
│   │   ├── agents/        # LangGraph agent definitions
│   │   ├── core/          # Config, logging, telemetry
│   │   ├── models/        # SQLAlchemy database models
│   │   ├── schemas/       # Pydantic validation schemas
│   │   └── services/      # Business logic services
│   ├── tests/             # Pytest test suite
│   └── pyproject.toml     # Python dependencies (UV)
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Route pages
│   │   ├── stores/        # Zustand state stores
│   │   └── api/           # API client
│   └── package.json       # Node dependencies
├── mcp-server/
│   └── src/
│       ├── server.py      # MCP server entry
│       └── tools/         # Dictionary, Grammar, Exercise tools
├── infra/
│   └── prometheus.yml     # Monitoring config
└── docker-compose.yml     # Development environment
```

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+
- Docker & Docker Compose

### Development Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd english-ai-tutor
```

2. **Backend setup**
```bash
cd backend

# Install UV package manager (Linux/Mac)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or on Windows PowerShell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

uv pip install -e ".[dev]"

# Copy environment file and configure
cp .env.example .env  # Linux/Mac
# copy .env.example .env  # Windows

# Start PostgreSQL (if not using Docker)
# Make sure PostgreSQL is running and create database:
# createdb english_tutor

# Run database migrations
alembic upgrade head

# Start development server
uvicorn src.api.main:app --reload
```

3. **Frontend setup**
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

4. **Using Docker Compose**
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

### Access Points
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Jaeger UI**: http://localhost:16686
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001

## API Overview

### Authentication
```bash
# Register
POST /api/v1/auth/register
{
  "email": "user@example.com",
  "name": "John Doe",
  "password": "securepassword"
}

# Login
POST /api/v1/auth/login
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

### Learning Sessions
```bash
# Start session
POST /api/v1/sessions
{
  "session_type": "practice",
  "module": "speaking",
  "skill": "speaking"
}

# Submit interaction (SSE stream)
POST /api/v1/sessions/{id}/interact
{
  "interaction_type": "answer",
  "content": {"text": "My answer..."}
}
```

### Vocabulary
```bash
# Get due cards
GET /api/v1/vocabulary/due

# Review card
POST /api/v1/vocabulary/{id}/review
{
  "quality": 4  # SM-2 quality rating 0-5
}
```

## Agent Architecture

```
┌──────────────────────────────────────┐
│         Orchestrator Agent           │
│    (Routes based on user intent)     │
└─────────────────┬────────────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
    ▼             ▼             ▼
┌───────┐   ┌─────────┐   ┌──────────┐
│ Tutor │   │ Assess  │   │ Speaking │
│ Agent │   │  Agent  │   │  Coach   │
└───────┘   └─────────┘   └──────────┘
```

## Database

### Migrations

The project uses Alembic for database migrations. Migrations are located in `backend/migrations/versions/`.

```bash
cd backend

# Apply all migrations (initialize database)
alembic upgrade head

# Create a new migration after model changes
alembic revision --autogenerate -m "description of changes"

# Rollback last migration
alembic downgrade -1

# Rollback all migrations
alembic downgrade base

# Show current migration status
alembic current

# Show migration history
alembic history
```

### Initial Schema

The database includes the following tables:
- `users` - User accounts with authentication
- `user_profiles` - Learning preferences and settings
- `user_progress` - Per-skill progress tracking
- `learning_sessions` - Study session records
- `session_interactions` - Individual exercise responses
- `exercises` - Reusable exercise content
- `vocabulary_cards` - Flashcards with SM-2 spaced repetition
- `card_reviews` - Review history for vocabulary
- `weekly_plans` - Personalized weekly learning plans
- `achievement_definitions` - Available achievements
- `user_achievements` - Earned achievements

### Seed Data

The second migration (`002_seed_achievements`) adds predefined achievements:
- Streak achievements (3, 7, 30, 100 days)
- Vocabulary milestones (50, 100, 500 words)
- Skill-based achievements (Speaking, Writing, Reading, Listening)
- Level progression (A2 → C2)
- Secret achievements (Night Owl, Early Bird)

## Testing

```bash
# Backend tests
cd backend
pytest --cov=src

# Run specific test file
pytest tests/test_spaced_repetition.py -v

# Frontend tests
cd frontend
npm test

# Linting
ruff check .
ruff format .
```

## Environment Variables

```env
# Backend
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=english_tutor

REDIS_HOST=localhost
REDIS_PORT=6379

AZURE_OPENAI_ENDPOINT=https://xxx.openai.azure.com
AZURE_OPENAI_API_KEY=xxx
AZURE_OPENAI_DEPLOYMENT=gpt-4o

AZURE_SPEECH_KEY=xxx
AZURE_SPEECH_REGION=eastus
```

## License

MIT License - see LICENSE file for details.
