from neo4j_store import (
    Neo4jStore,
    get_config,
)


config = get_config()

store = Neo4jStore(
    uri=config["uri"],
    username=config["username"],
    password=config["password"],
    database=config["database"],
)

try:
    store.verify_connectivity()

    print("Neo4j连接成功！")

    anchors = store.list_anchors()
    traces = store.list_traces()

    print("锚点数量：", len(anchors))
    print("传送迹数量：", len(traces))

finally:
    store.close()