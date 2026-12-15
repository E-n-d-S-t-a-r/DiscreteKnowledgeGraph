
from pathlib import Path
from engine import (
    load_graph,
    build_graph,
    get_anchor,
    get_outgoing_traces,
    get_incoming_traces
)
from visualize import draw_graph

BASE_DIR = Path(__file__).resolve().parent


def main():
    file_path = BASE_DIR / "data" / "graph.json"

    try:
        data = load_graph(file_path)
        G = build_graph(data)

    except (OSError, ValueError) as error:
        print("图谱构建失败：", error)
        return

    print("知识图谱构建成功！")
    print("图类型：", type(G).__name__)
    print("锚点数量：", G.number_of_nodes())
    print("传送迹数量：", G.number_of_edges())

    print("\n全部锚点：")

    for node_id, attributes in G.nodes(data=True):
        print(node_id, attributes["name"])

    print("\n全部传送迹：")

    for source, target, key in G.edges(keys=True):
        print(f"{source} --{key}--> {target}")

    print("\n查询锚点：tree")
    print(get_anchor(G, "tree"))

    print("\n图论的出边：")
    for trace in get_outgoing_traces(G, "graph"):
        print(trace)

    print("\n树的入边：")
    for trace in get_incoming_traces(G, "tree"):
        print(trace)

    print("\n树的入度：", G.in_degree("tree"))
    print("树的出度：", G.out_degree("tree"))

    output_dir = BASE_DIR / "output"
    output_dir.mkdir(exist_ok=True)

    draw_graph(
        G,
        output_path=output_dir / "knowledge_graph.png"
    )


if __name__ == "__main__":
    main()
