from collections import defaultdict

import networkx as nx
import plotly.graph_objects as go


RELATION_NAMES = {
    "contains": "包含",
    "prerequisite": "前置",
    "related": "关联"
}


def make_figure(
    graph_data,
    current_id,
    relation=None
):

    anchors = graph_data["anchors"]
    traces = graph_data["traces"]

    # 1. 建立仅用于计算布局的图
    layout_graph = nx.Graph()

    for anchor in anchors:
        layout_graph.add_node(anchor["id"])

    for trace in traces:
        layout_graph.add_edge(
            trace["source"],
            trace["target"]
        )

    # 2. 计算节点坐标
    pos = nx.spring_layout(
        layout_graph,
        seed=42,
        weight=None
    )

    fig = go.Figure()

    # 3. 按起点、终点整理传送迹
    edge_groups = defaultdict(list)

    for trace in traces:

        if (
            relation is not None
            and trace["relation"] != relation
        ):
            continue

        pair = (
            trace["source"],
            trace["target"]
        )

        edge_groups[pair].append(
            trace["relation"]
        )

    # 4. 绘制有向箭头及关系标签
    for (source, target), relations in (
        edge_groups.items()
    ):

        # 本版暂不绘制自环
        if source == target:
            continue

        x0, y0 = pos[source]
        x1, y1 = pos[target]

        color = (
            "#8B5CF6"
            if "prerequisite" in relations
            else "#94A3B8"
        )

        fig.add_annotation(
            x=x1,
            y=y1,
            ax=x0,
            ay=y0,
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            text="",
            showarrow=True,
            arrowhead=3,
            arrowsize=1,
            arrowwidth=1.5,
            arrowcolor=color,
            startstandoff=15,
            standoff=15
        )

        label = " / ".join(
            RELATION_NAMES.get(r, r)
            for r in relations
        )

        fig.add_annotation(
            x=(x0 + x1) / 2,
            y=(y0 + y1) / 2,
            text=label,
            showarrow=False,
            font=dict(size=10),
            yshift=8
        )

    # 5. 整理节点的显示属性
    ids = [a["id"] for a in anchors]

    names = [a["name"] for a in anchors]

    colors = [
        "#4389CC"
        if a["type"] == "teleport"
        else "#318A6D"
        for a in anchors
    ]

    symbols = [
        "circle"
        if a["type"] == "teleport"
        else "square"
        for a in anchors
    ]

    sizes = [
        34 if node_id == current_id else 25
        for node_id in ids
    ]

    # 6. 绘制节点
    fig.add_trace(
        go.Scatter(
            x=[pos[i][0] for i in ids],
            y=[pos[i][1] for i in ids],
            mode="markers+text",
            text=names,
            textposition="top center",

            customdata=[
                [node_id] for node_id in ids
            ],

            marker=dict(
                size=sizes,
                color=colors,
                symbol=symbols,
                line=dict(
                    width=1,
                    color="#64748B"
                )
            ),

            hovertemplate=(
                "%{text}<br>"
                "%{customdata[0]}"
                "<extra></extra>"
            )
        )
    )

    # 7. 设置图形交互方式
    fig.update_layout(
        height=570,
        showlegend=False,

        clickmode="event+select",
        dragmode="pan",

        xaxis=dict(
            visible=False
        ),

        yaxis=dict(
            visible=False,
            scaleanchor="x",
            scaleratio=1
        ),

        margin=dict(
            l=35,
            r=35,
            t=40,
            b=35
        )
    )

    return fig