import json
import os
from typing import List, Optional
from models import Node, Edge, GraphData
import networkx as nx
import uuid
from datetime import datetime, timezone

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "graph.json")


class KnowledgeGraph:
    def __init__(self):
        self.G = nx.DiGraph()
        self._load()

    def _load(self):
        if not os.path.exists(DATA_FILE):
            return
        with open(DATA_FILE) as f:
            data = json.load(f)
        for node in data.get("nodes", []):
            self.G.add_node(node["id"], **node)
        for edge in data.get("edges", []):
            self.G.add_edge(edge["source"], edge["target"], **edge)

    def _save(self):
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        nodes = [dict(self.G.nodes[n]) for n in self.G.nodes]
        edges = [dict(self.G.edges[u, v]) for u, v in self.G.edges]
        with open(DATA_FILE, "w") as f:
            json.dump({"nodes": nodes, "edges": edges}, f, indent=2)

    def get_graph(self) -> GraphData:
        nodes = [Node(**self.G.nodes[n]) for n in self.G.nodes]
        edges = [Edge(**self.G.edges[u, v]) for u, v in self.G.edges]
        return GraphData(nodes=nodes, edges=edges)

    def add_node(self, label: str, type: str) -> Node:
        for n in self.G.nodes:
            if self.G.nodes[n]["label"].lower() == label.lower():
                return Node(**self.G.nodes[n])
        node = Node(
            id=str(uuid.uuid4()),
            label=label,
            type=type,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.G.add_node(node.id, **node.model_dump())
        self._save()
        return node

    def add_edge(self, source_id: str, target_id: str, label: str) -> Optional[Edge]:
        if self.G.has_edge(source_id, target_id):
            return None
        edge = Edge(
            id=str(uuid.uuid4()),
            source=source_id,
            target=target_id,
            label=label,
        )
        self.G.add_edge(source_id, target_id, **edge.model_dump())
        self._save()
        return edge

    def delete_node(self, node_id: str) -> bool:
        if node_id not in self.G.nodes:
            return False
        self.G.remove_node(node_id)
        self._save()
        return True

    def search(self, query: str) -> List[Node]:
        q = query.lower()
        return [
            Node(**self.G.nodes[n])
            for n in self.G.nodes
            if q in self.G.nodes[n]["label"].lower()
        ]
