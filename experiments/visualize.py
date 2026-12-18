
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib import font_manager


def draw_graph(G, output_path=None):

    # 1. 尝试寻找支持中文的字体
    available_fonts = {
        font.name
        for font in font_manager.fontManager.ttflist
    }

    font_candidates = [
        "Microsoft YaHei",
        "SimHei",
        "PingFang SC",
        "Noto Sans CJK SC",
        "Source Han Sans SC"
    ]

    chinese_font = next(
        (
            font for font in font_candidates
            if font in available_fonts
        ),
        None
    )

    # 没有找到中文字体时，暂时显示节点编号
    font_name = chinese_font or "DejaVu Sans"

    labels = {
        node_id: attributes["name"]
        if chinese_font else node_id
        for node_id, attributes
        in G.nodes(data=True)
    }

    # 2. 计算节点位置
    pos = nx.shell_layout(G)

    # 3. 按照锚点类型设置颜色
    node_colors = [
        "#80B5E9"
        if G.nodes[node_id]["type"] == "teleport"
        else "#94D4AE"
        for node_id in G.nodes()
    ]

    # 4. 提取传送迹的关系类型
    edge_labels = {
        (source, target, key): attributes["relation"]
        for source, target, key, attributes
        in G.edges(keys=True, data=True)
    }

    # 5. 创建画布
    fig, ax = plt.subplots(figsize=(10, 7))

    # 6. 绘制知识图谱
    nx.draw_networkx(
        G,
        pos=pos,
        labels=labels,
        node_color=node_colors,
        node_size=2800,
        font_family=font_name,
        font_size=11,
        arrows=True,
        arrowsize=20,
        connectionstyle="arc3,rad=0.12",
        ax=ax
    )

    # 7. 绘制关系标签
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=edge_labels,
        connectionstyle="arc3,rad=0.12",
        node_size=2800,
        font_size=9,
        ax=ax
    )

    ax.set_axis_off()
    fig.tight_layout()

    # 8. 保存图像
    if output_path is not None:
        fig.savefig(
            output_path,
            dpi=180,
            bbox_inches="tight"
        )

        print("图像已保存：", output_path)

    # 9. 显示图像
    plt.show()
    plt.close(fig)
