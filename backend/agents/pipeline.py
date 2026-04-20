import json
import logging
from .query_understander import QueryUnderstander
from .entity_extractor import EntityExtractor
from .relationship_extractor import RelationshipExtractor
from .graph_parser import GraphParser

logger = logging.getLogger(__name__)


async def run_pipeline(text: str) -> dict:
    """
    Four-agent NL → knowledge graph pipeline.

    Returns {"nodes": [{text, type}], "edges": [{subject, predicate, object}]}.
    """
    # ── Agent 1: understand & decompose ────────────────────────────────────
    logger.info("[1/4] Query Understander")
    understood = await QueryUnderstander().run(text)
    cleaned = understood.get("cleaned_text", text)
    statements = understood.get("statements", [text])
    statements_block = "\n".join(f"- {s}" for s in statements)
    logger.debug("Statements: %s", statements)

    # ── Agent 2: extract entities ───────────────────────────────────────────
    logger.info("[2/4] Entity Extractor")
    entity_input = f"Text: {cleaned}\n\nStatements:\n{statements_block}"
    extracted = await EntityExtractor().run(entity_input)
    entities = extracted.get("entities", [])
    logger.debug("Entities: %s", entities)

    if not entities:
        logger.warning("No entities found — skipping relationship extraction")
        return {"nodes": [], "edges": []}

    # ── Agent 3: extract relationships ─────────────────────────────────────
    logger.info("[3/4] Relationship Extractor")
    rel_input = (
        f"Text: {cleaned}\n\n"
        f"Statements:\n{statements_block}\n\n"
        f"Entities:\n{json.dumps(entities, indent=2)}"
    )
    rel_result = await RelationshipExtractor().run(rel_input)
    relationships = rel_result.get("relationships", [])
    logger.debug("Relationships: %s", relationships)

    # ── Agent 4: validate & normalise ──────────────────────────────────────
    logger.info("[4/4] Graph Parser")
    parse_input = (
        f"Entities:\n{json.dumps(entities, indent=2)}\n\n"
        f"Relationships:\n{json.dumps(relationships, indent=2)}"
    )
    parsed = await GraphParser().run(parse_input)
    logger.info(
        "Pipeline complete — %d nodes, %d edges",
        len(parsed.get("nodes", [])),
        len(parsed.get("edges", [])),
    )

    return {
        "nodes": parsed.get("nodes", []),
        "edges": parsed.get("edges", []),
    }
