# Python 配置：3.14.0 64-bit

from pathlib import Path
from engine import load_graph, validate_graph

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "data" / "graph.json"

try:
    data = load_graph(file_path)
    validate_graph(data)

    print("知识图谱验证通过！")
    print("锚点数量：", len(data["anchors"]))
    print("传送迹数量：", len(data["traces"]))

except (OSError, ValueError) as error:
    print("知识图谱加载失败：", error)
