# SANO Backend

**Sentience-Aware Neural Orchestrator** — Predictive AI Customer Support Platform

## Quick Start

```bash
# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
copy .env.example .env        # Windows
# cp .env.example .env        # Linux/macOS
# Edit .env with your values

# 4. Run database migrations
alembic upgrade head

# 5. Start the server
uvicorn main:app --reload
```

API docs: http://localhost:8000/docs  
Health check: http://localhost:8000/health

## Project Structure

See architecture documentation for full explanation.
