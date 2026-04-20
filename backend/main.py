import logging
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import ollama_manager
from agents.pipeline import run_pipeline
from graph import KnowledgeGraph
from models import GraphData, Node, ProcessRequest, ProcessResponse

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(name)s  %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await ollama_manager.ensure_running()
    yield
    ollama_manager.shutdown()


app = FastAPI(title="DesktopDatabase API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

kg = KnowledgeGraph()


@app.post("/api/process", response_model=ProcessResponse)
async def process_text(req: ProcessRequest):
    result = await run_pipeline(req.text)

    nodes_map: dict[str, Node] = {}
    edges_added = []

    # Add all nodes first so edge lookups work
    for node_data in result["nodes"]:
        node = kg.add_node(node_data["text"], node_data["type"])
        nodes_map[node.label.lower()] = node

    for edge_data in result["edges"]:
        subj_key = edge_data.get("subject", "").lower()
        obj_key = edge_data.get("object", "").lower()
        predicate = edge_data.get("predicate", "related_to")

        subj_node = nodes_map.get(subj_key)
        obj_node = nodes_map.get(obj_key)

        if subj_node and obj_node:
            edge = kg.add_edge(subj_node.id, obj_node.id, predicate)
            if edge:
                edges_added.append(edge)
        else:
            logger.warning("Skipping edge — unknown node(s): %r → %r", subj_key, obj_key)

    return ProcessResponse(
        nodes_added=list(nodes_map.values()),
        edges_added=edges_added,
        graph=kg.get_graph(),
    )


@app.get("/api/graph", response_model=GraphData)
def get_graph():
    return kg.get_graph()


@app.delete("/api/nodes/{node_id}")
def delete_node(node_id: str):
    if not kg.delete_node(node_id):
        raise HTTPException(status_code=404, detail="Node not found")
    return {"ok": True}


@app.get("/api/search", response_model=List[Node])
def search(q: str):
    return kg.search(q)
