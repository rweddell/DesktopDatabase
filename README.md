# DesktopDatabase

A personal knowledge graph app. Type natural-language sentences and watch entities and relationships appear as an interactive force-directed graph — all processed locally with no cloud dependency.

## Prerequisites

| Tool | Version | Notes |
|------|---------|-------|
| [Ollama](https://ollama.com) | latest | Run `ollama pull llama3` after installing |
| Python | 3.13+ | Managed via `uv` |
| Node.js | 18+ | |

## Quick start

```bash
# 1 — Backend (from repo root)
uv pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
# → http://localhost:8000
```

```bash
# 2 — Frontend (separate terminal)
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

> **Ollama is managed automatically.** If `ollama serve` isn't already running when the backend starts, FastAPI's lifespan hook will launch it and wait up to 20 seconds for it to become ready. Make sure `ollama` is on your PATH.

## How it works

Natural language input is routed through a four-stage local LLM pipeline, each stage powered by `llama3` via Ollama:

```
User text
  └─▶ [1] Query Understander      normalise text, decompose into atomic statements
        └─▶ [2] Entity Extractor      identify named entities and classify their types
              └─▶ [3] Relationship Extractor   extract subject / predicate / object triples
                    └─▶ [4] Graph Parser             validate, deduplicate, normalise to snake_case
                              └─▶  Knowledge Graph  (NetworkX, persisted to backend/data/graph.json)
```

Each agent calls Ollama with `format="json"` and `temperature=0` for deterministic structured output, and automatically retries once if the model returns malformed JSON.

## Project layout

```
backend/
  main.py              FastAPI app + lifespan (auto-starts Ollama)
  graph.py             NetworkX knowledge graph + JSON persistence
  models.py            Pydantic schemas (Node, Edge, GraphData, …)
  ollama_manager.py    Detects / launches / shuts down ollama serve
  agents/
    base.py            BaseAgent — Ollama call, JSON parse, retry
    query_understander.py
    entity_extractor.py
    relationship_extractor.py
    graph_parser.py
    pipeline.py        Orchestrates all four agents
  data/
    graph.json         Persisted graph (created on first write)
  tests/               pytest suite (35 tests, all mocked — no Ollama required)

frontend/
  src/
    App.jsx            Root component, state, layout
    api.js             fetch wrappers for all API endpoints
    components/
      InputPanel.jsx   Natural-language text input
      GraphView.jsx    react-force-graph-2d canvas
      NodeDetail.jsx   Click-to-inspect floating card
  src/__tests__/       vitest suite (15 tests)
```

## API reference

| Method | Path | Body / Params | Description |
|--------|------|---------------|-------------|
| `POST` | `/api/process` | `{ "text": "…" }` | Run pipeline, update graph |
| `GET` | `/api/graph` | — | Full graph snapshot |
| `DELETE` | `/api/nodes/{id}` | — | Remove node and its edges |
| `GET` | `/api/search` | `?q=` | Filter nodes by label substring |

## Node types

`PERSON` · `ORG` · `GPE` · `LOC` · `PRODUCT` · `EVENT` · `CONCEPT`

## Running tests

```bash
# Backend (35 tests — Ollama not required)
.venv/Scripts/python -m pytest

# Frontend (15 tests)
cd frontend && npm test
```
