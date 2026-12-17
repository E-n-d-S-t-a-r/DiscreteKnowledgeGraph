from pathlib import Path

from .loader import load_manifest
from .validator import validate_graph
from .graph_builder import build_graph
from .service import KnowledgeService


BASE_DIR = Path(__file__).resolve().parents[1]


def create_service():

    manifest_path = (
        BASE_DIR
        / "data"
        / "manifest.json"
    )

    data = load_manifest(manifest_path)

    validate_graph(data)

    graph = build_graph(data)

    return KnowledgeService(graph)