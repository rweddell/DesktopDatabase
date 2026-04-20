"""Unit tests for KnowledgeGraph."""
import json
import pytest
from graph import KnowledgeGraph


# ── add_node ──────────────────────────────────────────────────────────────────

def test_add_node_returns_node_with_correct_fields(fresh_kg):
    node = fresh_kg.add_node("Alice", "PERSON")
    assert node.label == "Alice"
    assert node.type == "PERSON"
    assert node.id
    assert node.created_at


def test_add_node_deduplicates_case_insensitive(fresh_kg):
    n1 = fresh_kg.add_node("Alice", "PERSON")
    n2 = fresh_kg.add_node("alice", "PERSON")
    assert n1.id == n2.id
    assert len(fresh_kg.G.nodes) == 1


def test_add_node_persists_to_disk(graph_data_file, fresh_kg):
    fresh_kg.add_node("Alice", "PERSON")
    assert graph_data_file.exists()
    data = json.loads(graph_data_file.read_text())
    assert any(n["label"] == "Alice" for n in data["nodes"])


# ── add_edge ──────────────────────────────────────────────────────────────────

def test_add_edge_creates_edge(fresh_kg):
    alice = fresh_kg.add_node("Alice", "PERSON")
    acme = fresh_kg.add_node("Acme", "ORG")
    edge = fresh_kg.add_edge(alice.id, acme.id, "works_at")
    assert edge is not None
    assert edge.source == alice.id
    assert edge.target == acme.id
    assert edge.label == "works_at"


def test_add_edge_deduplicates(fresh_kg):
    alice = fresh_kg.add_node("Alice", "PERSON")
    acme = fresh_kg.add_node("Acme", "ORG")
    e1 = fresh_kg.add_edge(alice.id, acme.id, "works_at")
    e2 = fresh_kg.add_edge(alice.id, acme.id, "works_at")
    assert e1 is not None
    assert e2 is None
    assert fresh_kg.G.number_of_edges() == 1


# ── delete_node ───────────────────────────────────────────────────────────────

def test_delete_node_removes_node_and_edges(fresh_kg):
    alice = fresh_kg.add_node("Alice", "PERSON")
    acme = fresh_kg.add_node("Acme", "ORG")
    fresh_kg.add_edge(alice.id, acme.id, "works_at")

    result = fresh_kg.delete_node(alice.id)

    assert result is True
    assert alice.id not in fresh_kg.G.nodes
    assert fresh_kg.G.number_of_edges() == 0


def test_delete_nonexistent_node_returns_false(fresh_kg):
    assert fresh_kg.delete_node("not-a-real-id") is False


# ── search ────────────────────────────────────────────────────────────────────

def test_search_returns_matching_nodes(fresh_kg):
    fresh_kg.add_node("Alice", "PERSON")
    fresh_kg.add_node("Bob", "PERSON")
    fresh_kg.add_node("Acme Corp", "ORG")

    results = fresh_kg.search("ali")
    assert len(results) == 1
    assert results[0].label == "Alice"


def test_search_is_case_insensitive(fresh_kg):
    fresh_kg.add_node("Alice", "PERSON")
    assert len(fresh_kg.search("ALICE")) == 1


def test_search_no_match_returns_empty(fresh_kg):
    fresh_kg.add_node("Alice", "PERSON")
    assert fresh_kg.search("xyz") == []


# ── persistence ───────────────────────────────────────────────────────────────

def test_graph_survives_reload(graph_data_file):
    from graph import KnowledgeGraph

    kg1 = KnowledgeGraph()
    alice = kg1.add_node("Alice", "PERSON")
    acme = kg1.add_node("Acme", "ORG")
    kg1.add_edge(alice.id, acme.id, "works_at")

    kg2 = KnowledgeGraph()
    assert len(kg2.G.nodes) == 2
    assert len(kg2.G.edges) == 1
