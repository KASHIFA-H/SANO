<div align="center">
  <h1>🧠 Sentience-Aware Neural Orchestrator (SANO)</h1>
  <p><strong>Predictive AI Customer Support Platform</strong></p>
</div>

## 📖 Overview

**SANO (Sentience-Aware Neural Orchestrator)** is a next-generation predictive AI customer support platform. Unlike traditional reactive chatbots, SANO observes user behavior on your platform and proactively offers contextual assistance precisely when they need it most. By integrating seamlessly into any e-commerce site, SANO elevates customer experience, reduces bounce rates, and converts hesitant shoppers into satisfied buyers.

## ✨ Core Features

* 🔮 **Predictive Intervention:** SANO doesn't wait for users to ask for help. It identifies when a user is stuck or struggling and proactively triggers an intelligent assistance prompt.
* 👁️ **Behavioral Tracking:** Tracks real-time user metrics including cursor movement, page visits, and idle time to gauge user intent and confusion levels.
* 💬 **Context-Aware AI Chat:** An integrated AI assistant capable of understanding natural language to guide users through checkout, shipping inquiries, and return policies.
* 🔌 **Seamless Integration (Embed Script):** Drops seamlessly into any existing frontend (e.g., NovaCart) via a lightweight, optimized embed script. 
* ⚡ **High-Performance Architecture:** Built with a scalable Python/FastAPI backend and an ultra-fast React/Vite frontend.

## 🏗️ System Architecture

SANO is structured as a robust multi-service environment:
1. **Backend API (Python/FastAPI):** The core intelligence engine. Handles AI chat routing, behavioral data processing, and database operations.
2. **SANO Frontend (React):** The main management interface and the UI components for the chat widget.
3. **Embed Server (Static):** Serves the lightweight embed script that integrates the chat widget into host platforms.
4. **NovaCart Demo (React):** A mock e-commerce storefront demonstrating SANO in a real-world scenario.

## 🛠️ Technology Stack

* **Backend:** Python 3.8+, FastAPI, Uvicorn, SQLAlchemy, Alembic (Migrations).
* **Frontend:** React, TypeScript, Vite, Tailwind CSS.
* **Database:** SQLite (Default, configurable for PostgreSQL/MySQL).

## 🚀 Getting Started

You can run the entire stack using the provided quick-start scripts, or set up the services individually.

### Quick Start (All Services)

**On Windows:**
```cmd
START_ALL.bat
```

**On Linux/macOS:**
```bash
./START_ALL.sh
```

### Manual Setup Instructions

#### 1. Backend Setup
Navigate to the `backend/` directory:
```bash
# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
copy .env.example .env        # Windows
# cp .env.example .env        # Linux/macOS
# Edit .env with your specific values

# Run database migrations
alembic upgrade head

# Start the API server
uvicorn main:app --reload
```
*API Documentation available at: `http://localhost:8000/docs`*

#### 2. Frontend Setup
Navigate to the `frontend/` directory:
```bash
# Install Node dependencies
npm install

# Start the development server
npm run dev
```
*SANO Frontend available at: `http://localhost:3000` (default)*

#### 3. NovaCart Demo (Host Platform)
Navigate to the `novacart-frontend-phase1-1/` directory:
```bash
npm install
npm run dev
```
*NovaCart available at: `http://localhost:5173`*

## 🎬 How It Works (The User Flow)

1. **Initialization:** The NovaCart e-commerce site loads the SANO embed script on the client side.
2. **Monitoring:** The script actively monitors the user's cursor movements, pages visited, and time spent idle.
3. **Trigger:** If the user remains idle for a configured threshold (e.g., 2 minutes) or exhibits signs of cart abandonment, a proactive popup appears: *"Are you still looking?"*
4. **Engagement:** The user clicks the popup, instantly opening the intelligent chat interface.
5. **Resolution:** The user types a query (e.g., *"How do I checkout?"*), the SANO backend processes the context, and the AI delivers a tailored resolution.

## 🧪 Testing the System

Once all services are running, verify the integration:
1. Open the **NovaCart** site at `http://localhost:5173`.
2. Locate the **Blue Chat Bubble** in the bottom-right corner.
3. Click it and type `"Help"` to test the direct communication.
4. Leave the browser idle for **2 minutes** to test the predictive intervention popup.
5. Test common queries like:
   - *"How do I checkout?"*
   - *"What's shipping?"*
   - *"Can I return items?"*

## 🤝 Credits & Maintainers

Designed and maintained by [KASHIFA-H](https://github.com/KASHIFA-H).
For more architectural details, refer to the documents in the `Design Phase/` directory.
