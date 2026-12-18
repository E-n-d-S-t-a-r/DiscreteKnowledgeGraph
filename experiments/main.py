import networkx as nx
from pathlib import Path
from engine import (
    load_graph,
    build_graph,
    get_anchor,
    get_outgoing_traces,
    get_incoming_traces
)
from experiments.visualize import draw_graph
from experiments.graph_algorithms import (
    relation_subgraph,
    bfs_order,
    dfs_order,
    manual_transitive_closure,
    find_relation_cycle,
    prerequisite_nodes,
    learning_order
)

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

    # print("\n查询锚点：tree")
    # print(get_anchor(G, "tree"))

    # print("\n图论的出边：")
    # for trace in get_outgoing_traces(G, "graph"):
    #     print(trace)

    # print("\n树的入边：")
    # for trace in get_incoming_traces(G, "tree"):
    #     print(trace)

    # print("\n树的入度：", G.in_degree("tree"))
    # print("树的出度：", G.out_degree("tree"))

    # output_dir = BASE_DIR / "output"
    # output_dir.mkdir(exist_ok=True)

    # draw_graph(
    #     G,
    #     output_path=output_dir / "knowledge_graph.png"
    # )

    contains_graph = relation_subgraph(G, "contains")
    prerequisite_graph = relation_subgraph(G, "prerequisite")

    print("\n包含关系子图：")
    print("节点数量：", contains_graph.number_of_nodes())
    print("边数量：", contains_graph.number_of_edges())

    print("\n前置关系子图：")
    print("节点数量：", prerequisite_graph.number_of_nodes())
    print("边数量：", prerequisite_graph.number_of_edges())

    print("\n前置关系：")
    for source, target in prerequisite_graph.edges():
        print(source, "--prerequisite-->", target)

    print("\n从根开始进行包含关系BFS：")
    print(bfs_order(contains_graph, "dm"))

    print("\n从根开始进行包含关系DFS：")
    print(dfs_order(contains_graph, "dm"))

    networkx_bfs = list(
        nx.bfs_tree(
            contains_graph,
            source="dm"
        ).nodes()
    )

    networkx_dfs = list(
        nx.dfs_preorder_nodes(
            contains_graph,
            source="dm"
        )
    )

    print("\nNetworkX BFS：")
    print(networkx_bfs)

    print("\nNetworkX DFS：")
    print(networkx_dfs)

    print("\n路径可达性：")

    print(
        "connected_graph -> spanning_tree：",
        nx.has_path(
            prerequisite_graph,
            "connected_graph",
            "spanning_tree"
        )
    )

    print(
        "spanning_tree -> connected_graph：",
        nx.has_path(
            prerequisite_graph,
            "spanning_tree",
            "connected_graph"
        )
    )

    print("\n前置路径：")

    path = nx.shortest_path(
        prerequisite_graph,
        source="connected_graph",
        target="spanning_tree"
    )

    print(path)

    prerequisite_closure = nx.transitive_closure(
        prerequisite_graph,
        reflexive=False
    )

    print("\n前置关系传递闭包：")

    for source, target in prerequisite_closure.edges():
        print(source, "--prerequisite*-->", target)

    manual_closure = manual_transitive_closure(
        prerequisite_graph
    )

    print("\n手动传递闭包：")
    print(list(manual_closure.edges()))

    print("\nNetworkX传递闭包：")
    print(list(prerequisite_closure.edges()))

    print("\n前置关系是否为DAG：")

    print(
        nx.is_directed_acyclic_graph(
            prerequisite_graph
        )
    )

    cycle = find_relation_cycle(
        G,
        "prerequisite"
    )

    print("\n前置关系中的环：")
    print(cycle)

    print("\n全部前置关系的拓扑序：")

    if nx.is_directed_acyclic_graph(
        prerequisite_graph
    ):

        order = list(
            nx.topological_sort(
                prerequisite_graph
            )
        )

        print(order)

    else:
        print("前置关系存在环，不能进行拓扑排序")

    required = prerequisite_nodes(
        G,
        "spanning_tree"
    )

    print("\n生成树的全部前置知识：")
    print(sorted(required))

    print("\n生成树的学习顺序：")

    print(
        learning_order(
            G,
            "spanning_tree"
        )
    )


if __name__ == "__main__":
    main()
