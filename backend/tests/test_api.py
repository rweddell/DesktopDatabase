"""Integration tests for the FastAPI endpoints."""
import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path):
    """
    TestClient with:
    - Ollama lifespan calls mocked out
    - KnowledgeGraph redirected to a temp file
    """
    import graph as graph_module
    import main as main_module

    original_df = graph_module.DATA_FILE
    graph_module.DATA_FILE = str(tmp_path / "graph.json")
    main_module.kg = graph_module.KnowledgeGraph()

    with patch("ollama_manager.ensure_running", new=AsyncMock()), \
         patch("ollama_manager.shutdown"):
        with TestClient(main_module.app) as c:
            yield c

    graph_module.DATA_FILE = original_df


def _mock_pipeline(nodes, edges):
    return AsyncMock(return_value={"nodes": nodes, "edges": edges})


# ── GET /api/graph ────────────────────────────────────────────────────────────

def test_get_graph_initially_empty(client):
    resp = client.get("/api/graph")
    assert resp.status_code == 200
    body = resp.json()
    assert body["nodes"] == []
    assert body["edges"] == []


# ── POST /api/process ─────────────────────────────────────────────────────────

def test_process_creates_nodes_and_edges(client):
    pipeline = _mock_pipeline(
        nodes=[
            {"text": "Alice", "type": "PERSON"},
            {"text": "Acme Corp", "type": "ORG"},
        ],
        edges=[{"subject": "Alice", "predicate": "works_at", "object": "Acme Corp"}],
    )
    with patch("main.run_pipeline", pipeline):
        resp = client.post("/api/process", json={"text": "Alice works at Acme Corp"})

    assert resp.status_code == 200
    body = resp.json()
    assert len(body["nodes_added"]) == 2
    assert len(body["edges_added"]) == 1
    assert body["edges_added"][0]["label"] == "works_at"


def test_process_deduplicates_nodes_on_repeated_call(client):
    pipeline = _mock_pipeline(
        nodes=[{"text": "Alice", "type": "PERSON"}],
        edges=[],
    )
    with patch("main.run_pipeline", pipeline):
        client.post("/api/process", json={"text": "Alice"})
        client.post("/api/process", json={"text": "Alice again"})

    resp = client.get("/api/graph")
    assert len(resp.json()["nodes"]) == 1


def test_process_skips_edge_when_node_missing(client):
    """Edge referencing an unknown node label is silently dropped."""
    pipeline = _mock_pipeline(
        nodes=[{"text": "Alice", "type": "PERSON"}],
        edges=[{"subject": "Alice", "predicate": "knows", "object": "Ghost"}],
    )
    with patch("main.run_pipeline", pipeline):
        resp = client.post("/api/process", json={"text": "Alice knows Ghost"})

    assert resp.status_code == 200
    body = resp.json()
    assert len(body["edges_added"]) == 0


def test_process_returns_updated_graph(client):
    pipeline = _mock_pipeline(
        nodes=[{"text": "Alice", "type": "PERSON"}],
        edges=[],
    )
    with patch("main.run_pipeline", pipeline):
        resp = client.post("/api/process", json={"text": "Alice"})

    graph = resp.json()["graph"]
    assert any(n["label"] == "Alice" for n in graph["nodes"])


# ── GET /api/graph ─────────────────────────────────────────────────────────────

def test_get_graph_reflects_processed_nodes(client):
    pipeline = _mock_pipeline(
        nodes=[{"text": "Bob", "type": "PERSON"}],
        edges=[],
    )
    with patch("main.run_pipeline", pipeline):
        client.post("/api/process", json={"text": "Bob"})

    resp = client.get("/api/graph")
    labels = [n["label"] for n in resp.json()["nodes"]]
    assert "Bob" in labels


# ── DELETE /api/nodes/{id} ────────────────────────────────────────────────────

def test_delete_node(client):
    pipeline = _mock_pipeline(
        nodes=[{"text": "Alice", "type": "PERSON"}],
        edges=[],
    )
    with patch("main.run_pipeline", pipeline):
        process_resp = client.post("/api/process", json={"text": "Alice"})

    node_id = process_resp.json()["nodes_added"][0]["id"]
    del_resp = client.delete(f"/api/nodes/{node_id}")
    assert del_resp.status_code == 200

    graph = client.get("/api/graph").json()
    assert all(n["id"] != node_id for n in graph["nodes"])


def test_delete_nonexistent_node_returns_404(client):
    resp = client.delete("/api/nodes/does-not-exist")
    assert resp.status_code == 404


# ── GET /api/search ───────────────────────────────────────────────────────────

def test_search_returns_matching_nodes(client):
    pipeline = _mock_pipeline(
        nodes=[
            {"text": "Alice", "type": "PERSON"},
            {"text": "Bob", "type": "PERSON"},
        ],
        edges=[],
    )
    with patch("main.run_pipeline", pipeline):
        client.post("/api/process", json={"text": "Alice and Bob"})

    resp = client.get("/api/search?q=ali")
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) == 1
    assert results[0]["label"] == "Alice"
