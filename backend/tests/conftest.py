"""Shared fixtures for all backend tests."""
import json
import pytest
from unittest.mock import AsyncMock, MagicMock


# ── Graph fixtures ────────────────────────────────────────────────────────────

@pytest.fixture
def graph_data_file(tmp_path):
    """Redirect graph persistence to a temp file and return its path."""
    import graph as graph_module
    original = graph_module.DATA_FILE
    graph_module.DATA_FILE = str(tmp_path / "graph.json")
    yield tmp_path / "graph.json"
    graph_module.DATA_FILE = original


@pytest.fixture
def fresh_kg(graph_data_file):
    """A KnowledgeGraph instance backed by a throwaway temp file."""
    from graph import KnowledgeGraph
    return KnowledgeGraph()


# ── Ollama mock helpers ───────────────────────────────────────────────────────

def make_chat_response(payload: dict) -> MagicMock:
    """Build a fake ollama chat response containing JSON payload."""
    resp = MagicMock()
    resp.message.content = json.dumps(payload)
    return resp


def mock_ollama_client(payload: dict) -> AsyncMock:
    """Return a mock AsyncClient whose .chat() yields payload as JSON."""
    client = AsyncMock()
    client.chat.return_value = make_chat_response(payload)
    return client
