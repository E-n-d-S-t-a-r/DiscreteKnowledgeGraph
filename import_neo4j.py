from pathlib import Path

from engine import (
    load_graph,
    validate_graph,
)

from neo4j_store import (
    Neo4jStore,
    get_config,
)


BASE_DIR = Path(__file__).resolve().parent

graph_path = BASE_DIR / "data" / "graph.json"


data = load_graph(graph_path)

# 导入前先使用原有后端验证器
validate_graph(data)

config = get_config()

store = Neo4jStore(
    uri=config["uri"],
    username=config["username"],
    password=config["password"],
    database=config["database"],
)

try:
    store.verify_connectivity()
    store.ensure_constraints()
    store.import_graph(data)

    print("知识图谱导入成功！")

finally:
    store.close()