import networkx as nx


def build_graph(data):
    """
    将验证通过的知识图谱数据构建为MultiDiGraph。
    """

    graph = nx.MultiDiGraph()

    graph.graph["schema_version"] = (
        data["schema_version"]
    )

    for anchor in data["anchors"]:

        anchor_id = anchor["id"]

        attributes = {
            key: value
            for key, value in anchor.items()
            if key != "id"
        }

        graph.add_node(
            anchor_id,
            **attributes
        )

    for trace in data["traces"]:

        graph.add_edge(
            trace["source"],
            trace["target"],
            relation=trace["relation"],
            metadata=trace.get("metadata", {})
        )

    return graph