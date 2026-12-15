
import networkx as nx

# 创建一个空的有向多重图
G = nx.MultiDiGraph()

# 创建两个锚点
G.add_node(
    "A",
    name="知识点A",
    type="content"
)

G.add_node(
    "B",
    name="知识点B",
    type="content"
)

# 创建两条具有不同语义的传送迹
G.add_edge(
    "A",
    "B",
    key="prerequisite",
    relation="prerequisite"
)

G.add_edge(
    "A",
    "B",
    key="application",
    relation="application"
)

print("节点数量：", G.number_of_nodes())
print("边的数量：", G.number_of_edges())

print("全部节点：")
print(list(G.nodes(data=True)))

print("全部边：")
print(list(G.edges(keys=True, data=True)))
