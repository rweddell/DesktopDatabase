"""Tests for the multi-agent pipeline (Ollama calls are mocked)."""
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from tests.conftest import make_chat_response, mock_ollama_client


# ── BaseAgent ─────────────────────────────────────────────────────────────────

async def test_base_agent_parses_valid_json():
    from agents.base import BaseAgent

    client = mock_ollama_client({"answer": 42})
    with patch("agents.base.ollama.AsyncClient", return_value=client):
        agent = BaseAgent()
        agent.system_prompt = "test"
        result = await agent.run("hello")
    assert result == {"answer": 42}


async def test_base_agent_retries_on_invalid_json():
    from agents.base import BaseAgent

    bad_resp = MagicMock()
    bad_resp.message.content = "not json at all"
    good_resp = make_chat_response({"answer": 99})

    client = AsyncMock()
    client.chat.side_effect = [bad_resp, good_resp]

    with patch("agents.base.ollama.AsyncClient", return_value=client):
        agent = BaseAgent()
        agent.system_prompt = "test"
        result = await agent.run("hello")

    assert result == {"answer": 99}
    assert client.chat.call_count == 2


async def test_base_agent_raises_when_retry_also_fails():
    from agents.base import BaseAgent

    bad_resp = MagicMock()
    bad_resp.message.content = "still not json"

    client = AsyncMock()
    client.chat.return_value = bad_resp

    with patch("agents.base.ollama.AsyncClient", return_value=client):
        agent = BaseAgent()
        agent.system_prompt = "test"
        with pytest.raises(json.JSONDecodeError):
            await agent.run("hello")


# ── Individual agents ─────────────────────────────────────────────────────────

async def test_query_understander_returns_statements():
    from agents.query_understander import QueryUnderstander

    payload = {
        "cleaned_text": "Alice works at Acme Corp.",
        "statements": ["Alice works at Acme Corp"],
        "notes": "",
    }
    client = mock_ollama_client(payload)
    with patch("agents.base.ollama.AsyncClient", return_value=client):
        result = await QueryUnderstander().run("alice works at acme corp.")

    assert "statements" in result
    assert len(result["statements"]) >= 1


async def test_entity_extractor_returns_entity_list():
    from agents.entity_extractor import EntityExtractor

    payload = {
        "entities": [
            {"text": "Alice", "type": "PERSON"},
            {"text": "Acme Corp", "type": "ORG"},
        ]
    }
    client = mock_ollama_client(payload)
    with patch("agents.base.ollama.AsyncClient", return_value=client):
        result = await EntityExtractor().run("Alice works at Acme Corp")

    assert len(result["entities"]) == 2
    types = {e["type"] for e in result["entities"]}
    assert "PERSON" in types and "ORG" in types


async def test_relationship_extractor_returns_triples():
    from agents.relationship_extractor import RelationshipExtractor

    payload = {
        "relationships": [
            {"subject": "Alice", "predicate": "works_at", "object": "Acme Corp"}
        ]
    }
    client = mock_ollama_client(payload)
    with patch("agents.base.ollama.AsyncClient", return_value=client):
        result = await RelationshipExtractor().run("Alice works at Acme Corp")

    assert len(result["relationships"]) == 1
    r = result["relationships"][0]
    assert r["subject"] == "Alice"
    assert r["predicate"] == "works_at"
    assert r["object"] == "Acme Corp"


async def test_graph_parser_returns_nodes_and_edges():
    from agents.graph_parser import GraphParser

    payload = {
        "nodes": [
            {"text": "Alice", "type": "PERSON"},
            {"text": "Acme Corp", "type": "ORG"},
        ],
        "edges": [
            {"subject": "Alice", "predicate": "works_at", "object": "Acme Corp"}
        ],
    }
    client = mock_ollama_client(payload)
    with patch("agents.base.ollama.AsyncClient", return_value=client):
        result = await GraphParser().run("...")

    assert len(result["nodes"]) == 2
    assert len(result["edges"]) == 1


# ── Full pipeline ─────────────────────────────────────────────────────────────

async def test_pipeline_full_flow():
    from agents.pipeline import run_pipeline

    with (
        patch("agents.pipeline.QueryUnderstander") as MockQU,
        patch("agents.pipeline.EntityExtractor") as MockEE,
        patch("agents.pipeline.RelationshipExtractor") as MockRE,
        patch("agents.pipeline.GraphParser") as MockGP,
    ):
        MockQU.return_value.run = AsyncMock(return_value={
            "cleaned_text": "Alice works at Acme Corp.",
            "statements": ["Alice works at Acme Corp"],
        })
        MockEE.return_value.run = AsyncMock(return_value={
            "entities": [
                {"text": "Alice", "type": "PERSON"},
                {"text": "Acme Corp", "type": "ORG"},
            ]
        })
        MockRE.return_value.run = AsyncMock(return_value={
            "relationships": [
                {"subject": "Alice", "predicate": "works_at", "object": "Acme Corp"}
            ]
        })
        MockGP.return_value.run = AsyncMock(return_value={
            "nodes": [
                {"text": "Alice", "type": "PERSON"},
                {"text": "Acme Corp", "type": "ORG"},
            ],
            "edges": [
                {"subject": "Alice", "predicate": "works_at", "object": "Acme Corp"}
            ],
        })

        result = await run_pipeline("Alice works at Acme Corp")

    assert len(result["nodes"]) == 2
    assert len(result["edges"]) == 1
    assert result["edges"][0]["predicate"] == "works_at"


async def test_pipeline_returns_empty_when_no_entities_found():
    from agents.pipeline import run_pipeline

    with (
        patch("agents.pipeline.QueryUnderstander") as MockQU,
        patch("agents.pipeline.EntityExtractor") as MockEE,
    ):
        MockQU.return_value.run = AsyncMock(return_value={
            "cleaned_text": "hmm",
            "statements": ["hmm"],
        })
        MockEE.return_value.run = AsyncMock(return_value={"entities": []})

        result = await run_pipeline("hmm")

    assert result == {"nodes": [], "edges": []}
