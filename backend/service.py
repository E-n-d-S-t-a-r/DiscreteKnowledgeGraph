import networkx as nx

from .errors import (
    AnchorNotFoundError,
    InvalidRelationError,
    PrerequisiteCycleError,
)


ALLOWED_RELATIONS = {
    "contains",
    "prerequisite",
    "related",
}


class KnowledgeService:
    """
    面向前端和API的知识图谱业务服务。

    当前版本使用NetworkX图对象作为底层数据。
    以后可以替换为Neo4jRepository。
    """

    def __init__(self, graph):
        self.graph = graph

    def _require_anchor(self, anchor_id):
        if anchor_id not in self.graph:
            raise AnchorNotFoundError(
                f"锚点不存在：{anchor_id}"
            )

    def _check_relation(self, relation):
        if relation is not None:
            if relation not in ALLOWED_RELATIONS:
                raise InvalidRelationError(
                    f"未知关系类型：{relation}"
                )

    def get_anchor(self, anchor_id):
        """
        查询一个锚点。
        """

        self._require_anchor(anchor_id)

        attributes = dict(
            self.graph.nodes[anchor_id]
        )

        return {
            "id": anchor_id,
            **attributes,
        }

    def get_neighbors(
        self,
        anchor_id,
        relation=None
    ):
        """
        查询一个锚点的直接后继。
        """

        self._require_anchor(anchor_id)
        self._check_relation(relation)

        result = []

        for _, target, attributes in (
            self.graph.out_edges(
                anchor_id,
                data=True
            )
        ):

            edge_relation = (
                attributes.get("relation")
            )

            if (
                relation is not None
                and edge_relation != relation
            ):
                continue

            target_data = dict(
                self.graph.nodes[target]
            )

            result.append({
                "id": target,
                **target_data,
                "relation": edge_relation,
            })

        result.sort(
            key=lambda item: str(item["id"])
        )

        return result

    def get_prerequisites(self, anchor_id):
        """
        查询一个锚点的全部直接或间接前置知识。
        """

        self._require_anchor(anchor_id)

        prerequisite_graph = nx.DiGraph()

        prerequisite_graph.add_nodes_from(
            self.graph.nodes()
        )

        for source, target, attributes in (
            self.graph.edges(data=True)
        ):

            if (
                attributes.get("relation")
                == "prerequisite"
            ):
                prerequisite_graph.add_edge(
                    source,
                    target
                )

        return sorted(
            nx.ancestors(
                prerequisite_graph,
                anchor_id
            ),
            key=str
        )

    def learning_order(self, anchor_id):
        """
        返回目标知识点的一种合法学习顺序。
        """

        self._require_anchor(anchor_id)

        prerequisite_graph = nx.DiGraph()

        prerequisite_graph.add_nodes_from(
            self.graph.nodes()
        )

        for source, target, attributes in (
            self.graph.edges(data=True)
        ):

            if (
                attributes.get("relation")
                == "prerequisite"
            ):
                prerequisite_graph.add_edge(
                    source,
                    target
                )

        required = nx.ancestors(
            prerequisite_graph,
            anchor_id
        )

        required.add(anchor_id)

        scope = prerequisite_graph.subgraph(
            required
        ).copy()

        if not nx.is_directed_acyclic_graph(
            scope
        ):
            raise PrerequisiteCycleError(
                "目标知识点的前置关系存在循环"
            )

        return list(
            nx.lexicographical_topological_sort(
                scope,
                key=str
            )
        )

    def search(self, keyword):
        """
        按名称和内容搜索锚点。
        """

        keyword = keyword.strip().lower()

        if not keyword:
            return []

        result = []

        for anchor_id, attributes in (
            self.graph.nodes(data=True)
        ):

            name = str(
                attributes.get("name", "")
            ).lower()

            content = str(
                attributes.get("content", "")
            ).lower()

            if (
                keyword in name
                or keyword in content
            ):
                result.append({
                    "id": anchor_id,
                    **dict(attributes),
                })

        result.sort(
            key=lambda item: str(item["id"])
        )

        return result

    def get_graph(self):
        """
        返回可供前端绘制的完整知识图谱。
        """

        anchors = [
            self.get_anchor(node_id)
            for node_id in self.graph.nodes()
        ]

        traces = []

        for source, target, attributes in (
            self.graph.edges(data=True)
        ):

            traces.append({
                "source": source,
                "target": target,
                "relation": attributes["relation"],
                "metadata": attributes.get(
                    "metadata", {}
                )
            })

        return {
            "anchors": anchors,
            "traces": traces
        }

    def find_path(
        self,
        source,
        target,
        relation=None
    ):
        """
        查询指定关系下的一条最短有向路径。

        没有路径时返回None。
        """

        self._require_anchor(source)
        self._require_anchor(target)
        self._check_relation(relation)

        subgraph = nx.DiGraph()

        subgraph.add_nodes_from(
            self.graph.nodes()
        )

        for u, v, attributes in (
            self.graph.edges(data=True)
        ):

            if (
                relation is None
                or attributes["relation"] == relation
            ):
                subgraph.add_edge(u, v)

        try:
            return nx.shortest_path(
                subgraph,
                source=source,
                target=target
            )

        except nx.NetworkXNoPath:
            return None