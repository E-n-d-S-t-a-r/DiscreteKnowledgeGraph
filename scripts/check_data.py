from pathlib import Path

from backend.loader import load_manifest
from backend.validator import validate_graph


BASE_DIR = Path(__file__).resolve().parents[1]

manifest_path = (
    BASE_DIR
    / "data"
    / "manifest.json"
)

data = load_manifest(manifest_path)
validate_graph(data)

print("全部知识文件验证通过！")
print("锚点数量：", len(data["anchors"]))
print("传送迹数量：", len(data["traces"]))