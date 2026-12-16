from neo4j_store import (
    Neo4jStore,
    get_config,
    _import_graph_transaction
)

config = get_config()

store = Neo4jStore(
    uri=config["uri"],
    username=config["username"],
    password=config["password"],
    database=config["database"],
)

anchor = store.get_anchor("tree")
# print(anchor)

# print(
#     store.get_neighbors(
#         "graph",
#         relation="contains"
#     )
# )

print(
    store.get_direct_prerequisites("tree")
)