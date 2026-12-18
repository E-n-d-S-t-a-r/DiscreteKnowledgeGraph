import networkx as nx
from collections import deque


def _iter_edges(graph):
    """
    统一处理DiGraph和MultiDiGraph的边。
    """

    if graph.is_multigraph():
        yield from graph.edges(keys=True, data=True)

    else:
        for source, target, data in graph.edges(data=True):
            yield source, target, None, data


def relation_subgraph(graph, relation):
    """
    返回只包含指定关系类型的有向子图。

    relation可以是：
    - 一个字符串，例如 "prerequisite"
    - 一个字符串集合，例如 {"contains", "prerequisite"}
    """

    if isinstance(relation, str):
        relations = {relation}

    else:
        relations = set(relation)

    subgraph = nx.DiGraph()

    # 保留全部节点，包括孤立节点
    subgraph.add_nodes_from(graph.nodes(data=True))

    for source, target, key, attributes in _iter_edges(graph):

        if attributes.get("relation") in relations:
            subgraph.add_edge(
                source,
                target,
                relation=attributes["relation"]
            )

    return subgraph

from collections import deque


def _check_source(graph, source):
    """
    检查遍历起点是否存在。
    """

    if source not in graph:
        raise nx.NodeNotFound(f"锚点不存在：{source}")


def bfs_order(graph, source):
    """
    返回从source开始的BFS节点访问顺序。

    使用字符串排序保证测试结果稳定。

    算法流程：
    1. 将起点放入队列；
    2. 取出队首节点；
    3. 将尚未访问的后继节点加入队尾；
    4. 继续处理队首节点；
    5. 队列为空时结束。
    """

    _check_source(graph, source)

    queue = deque([source])
    visited = {source}
    order = []

    while queue:

        current = queue.popleft()
        order.append(current)

        neighbors = sorted(
            graph.successors(current),
            key=str
        )

        for neighbor in neighbors:

            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

    return order

def dfs_order(graph, source):
    """
    返回从source开始的DFS节点访问顺序。

    使用显式栈，避免初学阶段依赖递归。

    算法流程：
    1. 将起点入栈；
    2. 取出栈顶节点；
    3. 将尚未访问的后继节点按逆序入栈；
    4. 继续处理栈顶节点；
    5. 栈为空时结束。
    """

    _check_source(graph, source)

    stack = [source]
    visited = set()
    order = []

    while stack:

        current = stack.pop()

        if current in visited:
            continue

        visited.add(current)
        order.append(current)

        neighbors = sorted(
            graph.successors(current),
            key=str,
            reverse=True
        )

        for neighbor in neighbors:

            if neighbor not in visited:
                stack.append(neighbor)

    return order

def manual_transitive_closure(graph):
    """
    手动计算非自反传递闭包。

    对每个起点，寻找所有可达节点，
    然后为每个可达节点添加一条闭包边。
    """

    closure = nx.DiGraph()

    closure.add_nodes_from(graph.nodes(data=True))

    for source in graph.nodes():

        reachable = nx.descendants(
            graph,
            source
        )

        for target in reachable:
            closure.add_edge(source, target)

    return closure

def find_relation_cycle(graph, relation):
    """
    查找指定关系子图中的一个有向环。

    没有环时返回空列表。
    """

    subgraph = relation_subgraph(
        graph,
        relation
    )

    try:
        return nx.find_cycle(
            subgraph,
            orientation="original"
        )

    except nx.NetworkXNoCycle:
        return []

def prerequisite_nodes(graph, target_id):
    """
    返回目标知识点的全部直接或间接前置节点。
    """

    subgraph = relation_subgraph(
        graph,
        "prerequisite"
    )

    if target_id not in subgraph:
        raise nx.NodeNotFound(
            f"锚点不存在：{target_id}"
        )

    return nx.ancestors(
        subgraph,
        target_id
    )

def learning_order(graph, target_id):
    """
    返回学习目标知识点所需的一种合法学习顺序。

    顺序包含：
    - 所有直接或间接前置知识；
    - 目标知识点本身。
    """

    subgraph = relation_subgraph(
        graph,
        "prerequisite"
    )

    if target_id not in subgraph:
        raise nx.NodeNotFound(
            f"锚点不存在：{target_id}"
        )

    required_nodes = nx.ancestors(
        subgraph,
        target_id
    )

    required_nodes.add(target_id)

    required_graph = subgraph.subgraph(
        required_nodes
    ).copy()

    if not nx.is_directed_acyclic_graph(
        required_graph
    ):
        raise ValueError(
            "目标知识点的前置关系存在循环"
        )

    return list(
        nx.lexicographical_topological_sort(
            required_graph,
            key=str
        )
    )