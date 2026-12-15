
import json

ANCHOR_TYPES = {"teleport", "content"}
RELATION_TYPES = {"contains", "prerequisite"}


def load_graph(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_graph(data):
    if not isinstance(data, dict):
        raise ValueError("图谱必须是一个JSON对象")

    if data.get("schema_version") != "0.1":
        raise ValueError("不支持的构建语法版本")

    anchors = data.get("anchors")
    traces = data.get("traces")

    if not isinstance(anchors, list):
        raise ValueError("anchors必须是列表")

    if not isinstance(traces, list):
        raise ValueError("traces必须是列表")

    anchor_ids = set()

    for anchor in anchors:
        if not isinstance(anchor, dict):
            raise ValueError("锚点必须是对象")

        anchor_id = anchor.get("id")
        anchor_type = anchor.get("type")
        name = anchor.get("name")

        if not isinstance(anchor_id, str) or not anchor_id.strip():
            raise ValueError("锚点编号不能为空")

        if anchor_id in anchor_ids:
            raise ValueError(f"锚点编号重复：{anchor_id}")

        if not isinstance(anchor_type, str) or anchor_type not in ANCHOR_TYPES:
            raise ValueError(f"未知锚点类型：{anchor_type}")

        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"锚点名称不能为空：{anchor_id}")

        if anchor_type == "content":
            content = anchor.get("content")

            if not isinstance(content, str) or not content.strip():
                raise ValueError(f"内容锚点缺少正文：{anchor_id}")

        anchor_ids.add(anchor_id)

    trace_set = set()

    for trace in traces:
        if not isinstance(trace, dict):
            raise ValueError("传送迹必须是对象")

        source = trace.get("source")
        target = trace.get("target")
        relation = trace.get("relation")

        if not isinstance(source, str) or source not in anchor_ids:
            raise ValueError(f"起点不存在：{source}")

        if not isinstance(target, str) or target not in anchor_ids:
            raise ValueError(f"终点不存在：{target}")

        if not isinstance(relation, str) or relation not in RELATION_TYPES:
            raise ValueError(f"未知关系类型：{relation}")

        edge = (source, relation, target)

        if edge in trace_set:
            raise ValueError(f"传送迹重复：{edge}")

        trace_set.add(edge)

    return True
