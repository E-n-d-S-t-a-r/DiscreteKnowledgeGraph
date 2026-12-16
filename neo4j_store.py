import os

from dotenv import load_dotenv
from neo4j import GraphDatabase


load_dotenv()

ANCHOR_IMPORT_QUERY = """
UNWIND $anchors AS item
MERGE (a:Anchor {id: item.id})
SET a += item
"""


TRACE_IMPORT_QUERY = """
UNWIND $traces AS item
MATCH (source:Anchor {id: item.source})
MATCH (target:Anchor {id: item.target})
MERGE (source)-[trace:TRACE {
    relation: item.relation
}]->(target)
"""


def get_config():
    """
    从环境变量读取Neo4j连接配置。
    """

    names = [
        "NEO4J_URI",
        "NEO4J_USERNAME",
        "NEO4J_PASSWORD",
        "NEO4J_DATABASE",
    ]

    missing = [
        name for name in names
        if not os.getenv(name)
    ]

    if missing:
        raise RuntimeError(
            "缺少Neo4j配置：" + ", ".join(missing)
        )

    return {
        "uri": os.environ["NEO4J_URI"],
        "username": os.environ["NEO4J_USERNAME"],
        "password": os.environ["NEO4J_PASSWORD"],
        "database": os.environ["NEO4J_DATABASE"],
    }

def _import_graph_transaction(
    transaction,
    anchors,
    traces
):
    """
    在一个写事务中导入全部锚点和传送迹。
    """

    transaction.run(
        ANCHOR_IMPORT_QUERY,
        anchors=anchors
    ).consume()

    transaction.run(
        TRACE_IMPORT_QUERY,
        traces=traces
    ).consume()


class Neo4jStore:
    """
    Neo4j持久化和查询接口。
    """

    def __init__(
        self,
        uri,
        username,
        password,
        database
    ):
        self.database = database

        self.driver = GraphDatabase.driver(
            uri,
            auth=(username, password)
        )

    def verify_connectivity(self):
        """
        检查是否能够连接Neo4j。
        """

        self.driver.verify_connectivity()

    def close(self):
        """
        关闭驱动连接。
        """

        self.driver.close()

    def list_anchors(self):
        """
        查询全部锚点。
        """

        query = """
        MATCH (a:Anchor)
        RETURN
            a.id AS id,
            a.type AS type,
            a.name AS name,
            a.content AS content
        ORDER BY id
        """

        records, summary, keys = (
            self.driver.execute_query(
                query,
                database_=self.database
            )
        )

        return [
            record.data()
            for record in records
        ]

    def list_traces(self):
        """
        查询全部传送迹。
        """

        query = """
        MATCH (source:Anchor)
              -[trace:TRACE]->
              (target:Anchor)
        RETURN
            source.id AS source,
            trace.relation AS relation,
            target.id AS target
        ORDER BY source, relation, target
        """

        records, summary, keys = (
            self.driver.execute_query(
                query,
                database_=self.database
            )
        )

        return [
            record.data()
            for record in records
        ]

    def ensure_constraints(self):
        """
        创建锚点编号唯一性约束。
        """

        query = """
        CREATE CONSTRAINT anchor_id_unique IF NOT EXISTS
        FOR (a:Anchor)
        REQUIRE a.id IS UNIQUE
        """

        self.driver.execute_query(
            query,
            database_=self.database
        )

    def import_graph(self, data):
        """
        将已经验证的JSON图谱导入Neo4j。
        """

        with self.driver.session(
            database=self.database
        ) as session:

            session.execute_write(
                _import_graph_transaction,
                data["anchors"],
                data["traces"]
            )

    def get_anchor(self, anchor_id):
        """
        根据编号查询一个锚点。
        """

        query = """
        MATCH (a:Anchor {id: $anchor_id})
        RETURN
            a.id AS id,
            a.type AS type,
            a.name AS name,
            a.content AS content
        """

        records, summary, keys = (
            self.driver.execute_query(
                query,
                anchor_id=anchor_id,
                database_=self.database
            )
        )

        if not records:
            return None

        return records[0].data()

    def get_neighbors(
        self,
        anchor_id,
        relation=None
    ):
        """
        查询一个锚点的直接后继。

        relation为None时查询全部关系；
        否则只查询指定关系。
        """

        query = """
        MATCH (a:Anchor {id: $anchor_id})
              -[trace:TRACE]->
              (neighbor:Anchor)
        WHERE $relation IS NULL
           OR trace.relation = $relation
        RETURN
            neighbor.id AS id,
            neighbor.type AS type,
            neighbor.name AS name,
            trace.relation AS relation
        ORDER BY id
        """

        records, summary, keys = (
            self.driver.execute_query(
                query,
                anchor_id=anchor_id,
                relation=relation,
                database_=self.database
            )
        )

        return [
            record.data()
            for record in records
        ]

    def get_direct_prerequisites(
        self,
        anchor_id
    ):
        """
        查询指定锚点的直接前置知识。
        """

        query = """
        MATCH (prerequisite:Anchor)
              -[:TRACE {relation: "prerequisite"}]->
              (target:Anchor {id: $anchor_id})
        RETURN
            prerequisite.id AS id,
            prerequisite.type AS type,
            prerequisite.name AS name
        ORDER BY id
        """

        records, summary, keys = (
            self.driver.execute_query(
                query,
                anchor_id=anchor_id,
                database_=self.database
            )
        )

        return [
            record.data()
            for record in records
        ]