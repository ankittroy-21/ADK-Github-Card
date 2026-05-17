# GitHub Dev Card Generator

![Backend Status](https://img.shields.io/badge/Backend-FastAPI-success?style=for-the-badge)
![AI Engine](https://img.shields.io/badge/AI-Groq--Llama3.3-orange?style=for-the-badge)
![Style](https://img.shields.io/badge/Design-Neo--Brutalist-yellow?style=for-the-badge)
![Deployment](https://img.shields.io/badge/Docker-Ready-blue?style=for-the-badge)

## Overview

The GitHub Dev Card Generator is a specialized tool that analyzes public GitHub profiles to create visually striking, Neo-brutalist developer identity cards. It uses the GitHub REST API for data retrieval and Groq's Llama 3 models for intelligent profile analysis.

The system evaluates a developer's repository history, star counts, and primary languages to:
1. Assign a specific Archetype Tag (Hacker, Builder, Researcher, Designer, or Open Source Hero).
2. Generate a personalized Developer Vibe summary.
3. Inferred top technical skills.
4. Highlight top repositories with high-contrast styling.

## Tech Stack

- **Backend:** FastAPI (Python 3.12)
- **AI Analysis:** Groq API (Llama-3.1-8b-instant)
- **Frontend:** React (via CDN) with Tailwind CSS
- **Orchestration:** MCP (FastMCP) for tool modularity
- **Containerization:** Docker & Docker Compose
- **Deployment Target:** Google Cloud Run

## Archetype Tagging System

The AI agent analyzes profile data to assign one of these Neo-brutalist themed archetypes:
- **Hacker:** Focused on low-level systems, security, or complex problem-solving.
- **Builder:** Dedicated to creating products, frameworks, and scalable applications.
- **Researcher:** Deep dives into documentation, data analysis, and academic-style coding.
- **Designer:** Focuses on UI/UX, frontend aesthetics, and creative code.
- **Open Source Hero:** Heavily active in community projects and public collaborations.

## Local Setup and Installation

### Prerequisites

- Python 3.12 or higher
- `uv` (recommended) or `pip`
- Docker and Docker Compose (for containerized run)
- A Groq API Key
- A GitHub Personal Access Token (optional but recommended for rate limits)

### Environment Configuration

1. Clone the repository:
   ```bash
   git clone https://github.com/ankittroy-21/ADK-Github-Card
   cd ADK-Github-Card
   ```

2. Create a `.env` file in the `backend/` directory:
   ```bash
   touch backend/.env
   ```

3. Add your credentials:
   ```env
   GROQ_API_KEY=your_groq_key_here
   GITHUB_TOKEN=your_github_token_here
   ```

### Running with Docker (Easiest)

Build and start the entire stack:
```bash
docker-compose up --build
```
Access the frontend at `http://localhost`.

### Running Manually

**1. Start Backend:**
```bash
cd backend
uv pip install -r requirements.txt
uv run uvicorn main:app --host 0.0.0.0 --port 8080
```

**2. Open Frontend:**
Simply open `frontend/index.html` in your browser. Ensure the `BACKEND_URL` in the HTML (or via envsubst) points to `http://localhost:8080`.

## Repository Hygiene

This project includes a `.gitignore` to prevent credential leakage. Never commit the following files:
- `.env` (Sensitive API Keys)
- `__pycache__/`
- `.venv/`
- `static/cards/*.html` (User data)

## Deployment to Google Cloud Run

Both services are containerized and ready for Google Cloud:
1. Build images for Backend and Frontend.
2. Push to Google Artifact Registry.
3. Deploy to Cloud Run, ensuring the Frontend has the `BACKEND_URL` environment variable set to the Backend's service URL.
