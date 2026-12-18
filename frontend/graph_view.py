"""图谱显示层：全局、分类导航和局部视图，不修改后端知识图谱。"""

from collections import defaultdict
from math import cos, sin, pi, sqrt

import networkx as nx
import plotly.graph_objects as go


RELATION_NAMES = {
    "contains": "包含",
    "prerequisite": "前置",
    "related": "关联",
}

RELATION_COLORS = {
    "contains": "#94A3B8",
    "prerequisite": "#8B5CF6",
    "related": "#D97706",
}


def select_view(graph_data, current_id, relation=None,
                view="local", depth=1):
    """筛选展示范围。局部距离按筛选后的边忽略方向计算，
    但返回的传送迹保留原始方向和语义。
    """
    anchors = graph_data["anchors"]
    traces = [
        t for t in graph_data["traces"]
        if relation is None or t["relation"] == relation
    ]
    ids = {a["id"] for a in anchors}

    if view == "local":
        if depth < 1:
            raise ValueError("局部范围至少为1跳")
        graph = nx.Graph()
        graph.add_nodes_from(ids)
        graph.add_edges_from(
            (t["source"], t["target"]) for t in traces
            if t["source"] in ids and t["target"] in ids
        )
        visible = (
            set(nx.single_source_shortest_path_length(
                graph, current_id, cutoff=depth
            ))
            if current_id in graph else set()
        )
    elif view == "category":
        visible = {
            a["id"] for a in anchors if a["type"] == "teleport"
        }
    elif view == "global":
        visible = ids
    else:
        raise ValueError(f"未知图谱视图：{view}")

    return {
        "anchors": [a for a in anchors if a["id"] in visible],
        "traces": [
            t for t in traces
            if t["source"] in visible and t["target"] in visible
        ],
    }


def _layout(anchors, traces, current_id, view):
    ids = sorted(a["id"] for a in anchors)
    graph = nx.Graph()
    graph.add_nodes_from(ids)
    graph.add_edges_from(sorted(
        (t["source"], t["target"]) for t in traces
    ))

    if not ids:
        return {}

    if view == "local" and current_id in graph:
        # 按无向跳数分圈，当前锚点位于中心。
        distances = nx.single_source_shortest_path_length(
            graph, current_id
        )
        rings = defaultdict(list)
        for node_id in ids:
            if node_id != current_id:
                rings[distances[node_id]].append(node_id)
        pos = {current_id: (0.0, 0.0)}
        radius = 0.0
        for level, members in sorted(rings.items()):
            radius = max(radius + 1.0, len(members) * 0.22)
            for i, node_id in enumerate(members):
                angle = pi / 2 + 2 * pi * i / len(members)
                pos[node_id] = (
                    radius * cos(angle), radius * sin(angle)
                )
        return pos

    if view == "category":
        # 只使用包含关系决定层级；其他关系仍可绘制。
        hierarchy = nx.DiGraph()
        hierarchy.add_nodes_from(ids)
        hierarchy.add_edges_from(
            (t["source"], t["target"]) for t in traces
            if t["relation"] == "contains"
        )
        if hierarchy.number_of_edges() and nx.is_directed_acyclic_graph(hierarchy):
            pos = {}
            for level, generation in enumerate(nx.topological_generations(hierarchy)):
                members = sorted(generation)
                for i, node_id in enumerate(members):
                    pos[node_id] = (i - (len(members)-1)/2, -level)
            return pos

    # 全局视图采用固定随机种子的弹簧布局。
    return nx.spring_layout(
        graph, seed=42, weight=None,
        k=1.8 / sqrt(max(len(ids), 1)), iterations=150
    )


def make_figure(graph_data, current_id, relation=None, *,
                view="global", depth=1, label_mode="auto",
                show_edge_labels=False, height=700):
    """保留原来的前三个参数；新增视图与显示控制参数。"""
    visible = select_view(graph_data, current_id, relation, view, depth)
    anchors = visible["anchors"]
    traces = visible["traces"]
    # 全局/分类布局使用同一范围内的全部边，切换关系时位置尽量稳定。
    layout_data = (
        visible if view == "local" else
        select_view(graph_data, current_id, None, view, depth)
    )
    pos = _layout(anchors, layout_data["traces"], current_id, view)
    fig = go.Figure()
    if not anchors:
        fig.add_annotation(text="当前视图没有锚点", showarrow=False,
                           x=0.5, y=0.5, xref="paper", yref="paper")
        fig.update_layout(height=height, xaxis_visible=False, yaxis_visible=False)
        return fig

    n = len(anchors)
    names = {a["id"]: a["name"] for a in anchors}
    # 节点大小按当前可见节点数调整（像素）。
    base_size = 22 if n <= 12 else 16 if n <= 30 else 10
    sizes = {
        a["id"]: base_size + (7 if a["id"] == current_id else 0)
        for a in anchors
    }
    groups = defaultdict(list)
    for trace in traces:
        groups[(trace["source"], trace["target"])].append(trace["relation"])

    hx, hy, hover = [], [], []
    for (source, target), relations in groups.items():
        if source == target:
            continue  # 当前构建规范禁止自环
        x0, y0 = pos[source]
        x1, y1 = pos[target]
        label = " / ".join(RELATION_NAMES.get(r, r) for r in sorted(set(relations)))
        color = RELATION_COLORS.get(relations[0], "#94A3B8")
        if len(set(relations)) > 1:
            color = "#64748B"  # 多种语义合并绘制
        # 全局视图中淡化非当前锚点的边。
        emphasis = current_id in (source, target)
        fig.add_annotation(
            x=x1, y=y1, ax=x0, ay=y0,
            xref="x", yref="y", axref="x", ayref="y",
            text="", showarrow=True, arrowhead=3,
            arrowsize=0.8, arrowwidth=1.6 if emphasis else 1.0,
            arrowcolor=color, opacity=0.9 if emphasis else 0.45,
            startstandoff=sizes[source]/2 + 2,
            standoff=sizes[target]/2 + 2,
        )
        mx, my = (x0+x1)/2, (y0+y1)/2
        hx.append(mx)
        hy.append(my)
        hover.append(f"{names[source]} → {names[target]}<br>{label}")
        if show_edge_labels:
            fig.add_annotation(
                x=mx, y=my, text=label, showarrow=False,
                font=dict(size=10), yshift=7,
            )

    # 边中点提供悬停提示；没有节点ID，点击不会触发锚点跳转。
    if hx:
        fig.add_trace(go.Scatter(
            x=hx, y=hy, mode="markers",
            marker=dict(size=7, color="#94A3B8", opacity=0.25),
            hovertext=hover, hovertemplate="%{hovertext}<extra></extra>",
            showlegend=False,
        ))

    teleport_count = sum(a["type"] == "teleport" for a in anchors)
    labels = []
    for a in anchors:
        node_id = a["id"]
        show = (
            label_mode == "all"
            or node_id == current_id
            or (label_mode == "auto" and (
                n <= 12 or (a["type"] == "teleport" and teleport_count <= 12)
            ))
        )
        labels.append(a["name"] if show else "")

    ids = [a["id"] for a in anchors]
    fig.add_trace(go.Scatter(
        x=[pos[i][0] for i in ids], y=[pos[i][1] for i in ids],
        mode="markers+text", text=labels, textposition="top center",
        textfont=dict(size=12 if n <= 12 else 10),
        customdata=[[i] for i in ids],
        hovertext=[names[i] for i in ids],
        hovertemplate="%{hovertext}<br>%{customdata[0]}<extra></extra>",
        marker=dict(
            size=[sizes[i] for i in ids],
            color=["#4389CC" if a["type"] == "teleport" else "#318A6D" for a in anchors],
            symbol=["circle" if a["type"] == "teleport" else "square" for a in anchors],
            line=dict(
                width=[3 if i == current_id else 1 for i in ids],
                color=["#334155" if i == current_id else "#64748B" for i in ids],
            ),
        ),
        # 避免选择状态使其他节点过度淡化。
        unselected=dict(marker=dict(opacity=0.85)),
        showlegend=False,
    ))
    fig.update_layout(
        height=height, showlegend=False,
        clickmode="event+select", dragmode="pan",
        hovermode="closest",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
        margin=dict(l=45, r=45, t=45, b=45),
    )
    return fig
