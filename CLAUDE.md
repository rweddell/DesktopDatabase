# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

DesktopDatabase is a personal knowledge graph app: a Python FastAPI backend with a 4-agent Ollama/llama3 NLP pipeline, paired with a React + Vite frontend. Kept in separate top-level directories (`backend/` and `frontend/`).

Python runtime: **3.13.1** via pyenv-win, managed with **uv** (venv at `.venv/`).

## Architecture

- `backend/` — FastAPI service. NL input → 4-agent LLM pipeline → NetworkX graph → JSON persistence.
  - `agents/` — `BaseAgent`, `QueryUnderstander`, `EntityExtractor`, `RelationshipExtractor`, `GraphParser`, `pipeline.py`
  - `ollama_manager.py` — detects and auto-launches `ollama serve` on FastAPI startup via lifespan hook
  - `graph.py` — `KnowledgeGraph` wrapping NetworkX, persists to `backend/data/graph.json`
- `frontend/` — React SPA consuming the REST API. Force-directed graph via `react-force-graph-2d`.
- All LLM calls are local (Ollama/llama3); no external API keys needed.

## Development Commands

```bash
# Backend (run from repo root)
uv pip install -r backend/requirements.txt
uvicorn backend.main:app --reload            # http://localhost:8000

# Frontend
cd frontend && npm install && npm run dev    # http://localhost:5173

# Tests
.venv/Scripts/python -m pytest              # 35 backend tests (Ollama mocked)
cd frontend && npm test                      # 15 frontend tests
```

## Claude Workflow Rules

- Always plan before implementing; confirm the plan with the user for non-trivial changes.
- Frontend and backend must remain in separate directories.
- After each session: update README.md for user-facing changes and compress this file to stay under 100 lines.
- Keep token usage lean — avoid verbose comments and unnecessary boilerplate.
- All agent prompts live in `backend/agents/`. Each agent has a single focused `system_prompt`.
- Tests must remain runnable without a live Ollama instance (mock all `ollama.AsyncClient` calls).

## Session History

- **2026-04-19** — Initial scaffold: FastAPI + spaCy + NetworkX backend; React + Vite + react-force-graph-2d frontend.
- **2026-04-19** — Replaced spaCy with a 4-agent Ollama/llama3 pipeline (`backend/agents/`). Added `ollama_manager.py` to auto-start `ollama serve` via FastAPI lifespan.
- **2026-04-19** — Added full test suite: 35 backend tests (pytest + pytest-asyncio) and 15 frontend tests (vitest + @testing-library/react). All Ollama calls mocked.
