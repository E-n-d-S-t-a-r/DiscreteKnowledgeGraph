import os
from pathlib import Path

from .loader import load_manifest
from .validator import validate_graph
from .graph_builder import build_graph
from .service import KnowledgeService


BASE_DIR = Path(__file__).resolve().parents[1]


def resolve_source(source=None):
    """Explicit selection takes precedence over the process environment."""
    if source is None:
        source = os.getenv("KG_SOURCE", "json")
    source = source.strip().lower()
    if source not in {"json", "neo4j"}:
        raise ValueError(f"未知知识图谱来源：{source}")
    return source


def create_service(source=None):
    source = resolve_source(source)

    if source == "json":

        data = load_manifest(
            BASE_DIR / "data" / "manifest.json"
        )

    else:

        from .repository import load_snapshot

        data = load_snapshot()

    validate_graph(data)

    graph = build_graph(data)

    return KnowledgeService(graph)
