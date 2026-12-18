from pathlib import Path

from engine import load_graph
from engine import build_graph
from experiments.graph_algorithms import (
    relation_subgraph,
    bfs_order,
    dfs_order,
    prerequisite_nodes,
    manual_transitive_closure,
    learning_order,
    find_relation_cycle,
)


BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "data" / "graph.json"


data = load_graph(file_path)
graph = build_graph(data)


# 1. 关系子图
prerequisite_graph = relation_subgraph(
    graph,
    "prerequisite"
)

assert prerequisite_graph.number_of_edges() == 2


# 2. BFS和DFS
bfs_result = bfs_order(
    prerequisite_graph,
    "connected_graph"
)

dfs_result = dfs_order(
    prerequisite_graph,
    "connected_graph"
)

assert bfs_result == [
    "connected_graph",
    "tree",
    "spanning_tree",
]

assert dfs_result == [
    "connected_graph",
    "tree",
    "spanning_tree",
]


# 3. 前置节点
required = prerequisite_nodes(
    graph,
    "spanning_tree"
)

assert required == {
    "connected_graph",
    "tree",
}


# 4. 传递闭包
closure = manual_transitive_closure(graph)

assert closure.has_edge(
    "connected_graph",
    "spanning_tree"
)


# 5. 环检测
cycle = find_relation_cycle(
    graph,
    "prerequisite"
)

assert cycle == []


# 6. 学习顺序
order = learning_order(
    graph,
    "spanning_tree"
)

assert order == [
    "connected_graph",
    "tree",
    "spanning_tree",
]


print("L4全部测试通过！")