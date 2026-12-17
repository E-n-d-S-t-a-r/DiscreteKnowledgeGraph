from pathlib import Path

from fastapi import (
    FastAPI,
    HTTPException,
)

from backend.errors import (
    AnchorNotFoundError,
    InvalidRelationError,
    PrerequisiteCycleError,
)

from backend.graph_builder import build_graph
from backend.loader import load_manifest
from backend.service import KnowledgeService
from backend.validator import validate_graph


BASE_DIR = Path(__file__).resolve().parents[1]

manifest_path = (
    BASE_DIR
    / "data"
    / "manifest.json"
)

data = load_manifest(manifest_path)
validate_graph(data)

graph = build_graph(data)
service = KnowledgeService(graph)

app = FastAPI(
    title="Discrete Knowledge Graph API",
    version="0.1.0",
)


def success(data):
    return {
        "data": data,
        "error": None,
        "meta": {
            "api_version": "0.1",
            "schema_version": "0.2",
        },
    }


def failure(code, message):
    return {
        "data": None,
        "error": {
            "code": code,
            "message": message,
        },
        "meta": {
            "api_version": "0.1",
            "schema_version": "0.2",
        },
    }


@app.get("/health")
def health():
    return success({
        "status": "ok",
    })


@app.get("/anchors/{anchor_id}")
def get_anchor(anchor_id: str):
    try:
        result = service.get_anchor(anchor_id)
        return success(result)

    except AnchorNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=failure(
                "ANCHOR_NOT_FOUND",
                str(error),
            ),
        )


@app.get("/anchors/{anchor_id}/neighbors")
def get_neighbors(
    anchor_id: str,
    relation: str | None = None,
):
    try:
        result = service.get_neighbors(
            anchor_id,
            relation=relation,
        )

        return success({
            "items": result,
        })

    except AnchorNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=failure(
                "ANCHOR_NOT_FOUND",
                str(error),
            ),
        )

    except InvalidRelationError as error:
        raise HTTPException(
            status_code=400,
            detail=failure(
                "INVALID_RELATION",
                str(error),
            ),
        )


@app.get("/anchors/{anchor_id}/prerequisites")
def get_prerequisites(anchor_id: str):
    try:
        result = service.get_prerequisites(
            anchor_id
        )

        return success({
            "items": result,
        })

    except AnchorNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=failure(
                "ANCHOR_NOT_FOUND",
                str(error),
            ),
        )


@app.get("/anchors/{anchor_id}/learning-order")
def learning_order(anchor_id: str):
    try:
        result = service.learning_order(
            anchor_id
        )

        return success({
            "items": result,
        })

    except AnchorNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=failure(
                "ANCHOR_NOT_FOUND",
                str(error),
            ),
        )

    except PrerequisiteCycleError as error:
        raise HTTPException(
            status_code=422,
            detail=failure(
                "PREREQUISITE_CYCLE",
                str(error),
            ),
        )


@app.get("/search")
def search(keyword: str):
    return success({
        "items": service.search(keyword),
    })


@app.get("/graph")
def get_graph():

    return success(
        service.get_graph()
    )


@app.get("/path")
def find_path(
    source: str,
    target: str,
    relation: str | None = None
):

    try:

        result = service.find_path(
            source,
            target,
            relation
        )

        return success({
            "path": result
        })

    except AnchorNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=failure(
                "ANCHOR_NOT_FOUND",
                str(error)
            )
        )

    except InvalidRelationError as error:

        raise HTTPException(
            status_code=400,
            detail=failure(
                "INVALID_RELATION",
                str(error)
            )
        )