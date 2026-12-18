import networkx as nx
import re


ANCHOR_TYPES = {
    "teleport",
    "content",
}

RELATION_TYPES = {
    "contains",
    "prerequisite",
    "related",
}

ID_PATTERN = re.compile(
    r"[A-z][A-z0-9_]*(\.[A-z][A-z0-9_]*)+"
)


class GraphValidationError(Exception):
    """知识图谱数据不符合规范。"""


def validate_graph(data):
    """
    验证合并后的知识图谱数据。
    """

    if not isinstance(data, dict):
        raise GraphValidationError(
            "图谱根对象必须是JSON对象"
        )

    if data.get("schema_version") != "0.3":
        raise GraphValidationError(
            "只支持schema_version=0.3"
        )

    anchors = data.get("anchors")
    traces = data.get("traces")

    if not isinstance(anchors, list):
        raise GraphValidationError(
            "anchors必须是列表"
        )

    if not isinstance(traces, list):
        raise GraphValidationError(
            "traces必须是列表"
        )

    anchor_ids = set()

    for index, anchor in enumerate(anchors):

        if not isinstance(anchor, dict):
            raise GraphValidationError(
                f"第{index}个锚点必须是对象"
            )

        anchor_id = anchor.get("id")
        anchor_type = anchor.get("type")
        name = anchor.get("name")

        if not isinstance(anchor_id, str):
            raise GraphValidationError(
                f"第{index}个锚点的id必须是字符串"
            )

        if not ID_PATTERN.fullmatch(anchor_id):
            raise GraphValidationError(
                f"非法锚点编号：{anchor_id}"
            )

        if not anchor_id.strip():
            raise GraphValidationError(
                f"第{index}个锚点的id不能为空"
            )

        if "." not in anchor_id:
            raise GraphValidationError(
                f"锚点编号必须包含命名空间：{anchor_id}"
            )

        if anchor_id in anchor_ids:
            raise GraphValidationError(
                f"锚点编号重复：{anchor_id}"
            )

        if anchor_type not in ANCHOR_TYPES:
            raise GraphValidationError(
                f"未知锚点类型：{anchor_type}"
            )

        if not isinstance(name, str):
            raise GraphValidationError(
                f"锚点名称必须是字符串：{anchor_id}"
            )

        if not name.strip():
            raise GraphValidationError(
                f"锚点名称不能为空：{anchor_id}"
            )

        if anchor_type == "content":

            content = anchor.get("content")

            if not isinstance(content, str):
                raise GraphValidationError(
                    f"内容锚点缺少content：{anchor_id}"
                )

            if not content.strip():
                raise GraphValidationError(
                    f"内容锚点content不能为空：{anchor_id}"
                )

        metadata = anchor.get("metadata", {})

        if not isinstance(metadata, dict):
            raise GraphValidationError(
                f"metadata必须是对象：{anchor_id}"
            )

        anchor_ids.add(anchor_id)
        
        anchor_types = {
            anchor["id"]: anchor["type"]
            for anchor in anchors
        }

    trace_keys = set()
    prerequisite_graph = nx.DiGraph()
    prerequisite_graph.add_nodes_from(anchor_ids)
    contains_graph = nx.DiGraph()
    contains_graph.add_nodes_from(anchor_ids)

    for index, trace in enumerate(traces):

        if not isinstance(trace, dict):
            raise GraphValidationError(
                f"第{index}条传送迹必须是对象"
            )

        source = trace.get("source")
        target = trace.get("target")
        relation = trace.get("relation")

        if source not in anchor_ids:
            raise GraphValidationError(
                f"传送迹起点不存在：{source}"
            )

        if target not in anchor_ids:
            raise GraphValidationError(
                f"传送迹终点不存在：{target}"
            )

        if relation not in RELATION_TYPES:
            raise GraphValidationError(
                f"未知关系类型：{relation}"
            )

        if source == target:
            raise GraphValidationError(
                f"不允许自环：{source}"
            )

        if relation == "contains":
            if anchor_types[source] != "teleport":
                raise GraphValidationError(
                    f"包含关系的起点必须是传送锚点："
                    f"{source}"
                )
            contains_graph.add_edge(
                source,
                target
            )

        # if relation == "prerequisite":
        #     if (
        #         anchor_types[source] != "content"
        #         or anchor_types[target] != "content"
        #     ):
        #         raise GraphValidationError(
        #             "前置关系必须连接两个内容锚点"
        #         )

        trace_key = (
            source,
            relation,
            target
        )

        if trace_key in trace_keys:
            raise GraphValidationError(
                f"传送迹重复：{trace_key}"
            )

        trace_keys.add(trace_key)

        if relation == "prerequisite":
            prerequisite_graph.add_edge(
                source,
                target
            )

    if not nx.is_directed_acyclic_graph(
        prerequisite_graph
    ):
        raise GraphValidationError(
            "prerequisite关系存在有向环"
        )

    if not nx.is_directed_acyclic_graph(
        contains_graph
    ):
        raise GraphValidationError(
            "contains关系存在有向环"
        )

    return True