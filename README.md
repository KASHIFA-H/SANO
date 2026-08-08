# Sentience-Aware Neural Orchestrator (SANO)

**Sentience-Aware Neural Orchestrator (SANO)** is a Predictive AI Customer Support Platform.

## Features
- **Predictive AI**: Anticipates customer issues before they escalate.
- **Neural Orchestration**: intelligently routes and handles support tickets.
- **Full-Stack Application**: Fast, modern frontend with a robust, scalable backend.
- **RESTful API**: Easily integrate with other services.

## Setup Instructions

### Prerequisites
- Node.js (for frontend)
- Python 3.8+ (for backend)

### Backend Setup
1. Navigate to the `backend` directory.
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   # source .venv/bin/activate   # Linux/macOS
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment:
   ```bash
   copy .env.example .env        # Windows
   # cp .env.example .env        # Linux/macOS
   ```
   Edit `.env` with your desired configuration values.
5. Run database migrations:
   ```bash
   alembic upgrade head
   ```
6. Start the server:
   ```bash
   uvicorn main:app --reload
   ```
   API Docs will be available at `http://localhost:8000/docs`.

### Frontend Setup
1. Navigate to the `frontend` directory.
2. Install dependencies (using npm or yarn):
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```

## Project Structure
- `backend/` - Python/FastAPI backend application.
- `frontend/` - React frontend application.
- `Design Phase/` - Documentation and design files.

## Credits
Created and maintained by [KASHIFA-H](https://github.com/KASHIFA-H).
