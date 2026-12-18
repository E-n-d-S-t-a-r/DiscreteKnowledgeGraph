import json
from urllib.parse import urlparse

from neo4j import GraphDatabase

from neo4j_store import get_config
from .validator import validate_graph


SCHEMA_VERSION = "0.3"


def encode_properties(item):

    properties = {
        key: value
        for key, value in item.items()
        if key not in {"metadata", "source", "target"}
    }

    properties["metadata_json"] = json.dumps(
        item.get("metadata", {}),
        ensure_ascii=False
    )

    return properties


def decode_properties(properties):

    result = dict(properties)

    metadata_json = result.pop(
        "metadata_json",
        "{}"
    )

    result["metadata"] = json.loads(metadata_json)

    return result


def read_snapshot_tx(tx):

    anchors = []

    for record in tx.run("""
        MATCH (a:Anchor)
        RETURN properties(a) AS props
    """):

        properties = dict(record["props"])

        if (
            properties.pop("_schema_version", None)
            != SCHEMA_VERSION
        ):
            raise ValueError(
                "数据库图谱版本不匹配，请重新导入"
            )

        anchors.append(
            decode_properties(properties)
        )

    traces = []

    for record in tx.run("""
        MATCH (a:Anchor)-[r:TRACE]->(b:Anchor)
        RETURN a.id AS source,
               b.id AS target,
               properties(r) AS props
    """):

        traces.append({
            **decode_properties(record["props"]),
            "source": record["source"],
            "target": record["target"]
        })

    return {
        "schema_version": SCHEMA_VERSION,
        "anchors": anchors,
        "traces": traces
    }


def canonical(data):
    """
    消除列表顺序及可选metadata缺省值的影响，
    用于比较导入前后的知识数据。
    """

    anchors = [
        {**a, "metadata": a.get("metadata", {})}
        for a in data["anchors"]
    ]

    traces = [
        {**t, "metadata": t.get("metadata", {})}
        for t in data["traces"]
    ]

    return {
        "schema_version": data["schema_version"],
        "anchors": sorted(
            anchors,
            key=lambda a: a["id"]
        ),
        "traces": sorted(
            traces,
            key=lambda t: (
                t["source"],
                t["relation"],
                t["target"]
            )
        )
    }


def replace_snapshot_tx(tx, data):

    # 检查数据库中是否存在其他用途的数据
    other_nodes = tx.run("""
        MATCH (n)
        WHERE NOT n:Anchor
        RETURN count(n) AS total
    """).single()["total"]

    other_edges = tx.run("""
        MATCH ()-[r]->()
        WHERE type(r) <> 'TRACE'
        RETURN count(r) AS total
    """).single()["total"]

    if other_nodes or other_edges:
        raise RuntimeError(
            "数据库存在其他类型的数据，拒绝重建"
        )

    # 仅限专用课程项目数据库
    tx.run("""
        MATCH (a:Anchor)
        DETACH DELETE a
    """).consume()

    anchors = []

    for anchor in data["anchors"]:

        properties = encode_properties(anchor)

        properties["_schema_version"] = (
            SCHEMA_VERSION
        )

        anchors.append(properties)

    tx.run("""
        UNWIND $anchors AS item
        CREATE (a:Anchor)
        SET a = item
    """, anchors=anchors).consume()

    traces = [
        {
            "source": trace["source"],
            "target": trace["target"],
            "properties": encode_properties(trace)
        }
        for trace in data["traces"]
    ]

    tx.run("""
        UNWIND $traces AS item
        MATCH (a:Anchor {id: item.source})
        MATCH (b:Anchor {id: item.target})
        CREATE (a)-[r:TRACE]->(b)
        SET r = item.properties
    """, traces=traces).consume()

    restored = read_snapshot_tx(tx)

    validate_graph(restored)

    if canonical(data) != canonical(restored):

        raise RuntimeError(
            "数据库写入后的图谱与源文件不一致"
        )


def replace_snapshot(data, confirmed=False):

    validate_graph(data)

    if not confirmed:
        raise RuntimeError(
            "必须明确确认重建专用数据库"
        )

    config = get_config()

    hostname = urlparse(config["uri"]).hostname

    if hostname not in {
        "localhost",
        "127.0.0.1",
        "::1"
    }:
        raise RuntimeError(
            "教学版只允许重建本地数据库"
        )

    with GraphDatabase.driver(
        config["uri"],
        auth=(
            config["username"],
            config["password"]
        )
    ) as driver:

        with driver.session(
            database=config["database"]
        ) as session:

            session.execute_write(
                replace_snapshot_tx,
                data
            )


def load_snapshot():

    config = get_config()

    with GraphDatabase.driver(
        config["uri"],
        auth=(
            config["username"],
            config["password"]
        )
    ) as driver:

        with driver.session(
            database=config["database"]
        ) as session:

            data = session.execute_read(
                read_snapshot_tx
            )

    validate_graph(data)

    return data