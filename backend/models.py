from pydantic import BaseModel
from typing import List


class Node(BaseModel):
    id: str
    label: str
    type: str
    created_at: str


class Edge(BaseModel):
    id: str
    source: str
    target: str
    label: str


class GraphData(BaseModel):
    nodes: List[Node]
    edges: List[Edge]


class ProcessRequest(BaseModel):
    text: str


class ProcessResponse(BaseModel):
    nodes_added: List[Node]
    edges_added: List[Edge]
    graph: GraphData
