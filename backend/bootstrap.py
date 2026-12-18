import os
from pathlib import Path

from .loader import load_manifest
from .validator import validate_graph
from .graph_builder import build_graph
from .service import KnowledgeService


BASE_DIR = Path(__file__).resolve().parents[1]


def create_service():

    source = os.getenv(
        "KG_SOURCE",
        "json"
    )

    if source == "json":

        data = load_manifest(
            BASE_DIR / "data" / "manifest.json"
        )

    elif source == "neo4j":

        from .repository import load_snapshot

        data = load_snapshot()

    else:

        raise ValueError(
            f"未知知识图谱来源：{source}"
        )

    validate_graph(data)

    graph = build_graph(data)

    return KnowledgeService(graph)