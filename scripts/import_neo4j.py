import argparse
from pathlib import Path

from backend.loader import load_manifest
from backend.repository import replace_snapshot


BASE_DIR = Path(__file__).resolve().parents[1]


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--replace-local",
        action="store_true",
        help="确认替换专用本地Neo4j知识图谱"
    )

    args = parser.parse_args()

    data = load_manifest(
        BASE_DIR / "data" / "manifest.json"
    )

    replace_snapshot(
        data,
        confirmed=args.replace_local
    )

    print("知识图谱同步成功！")

    print("锚点数量：", len(data["anchors"]))
    print("传送迹数量：", len(data["traces"]))


if __name__ == "__main__":
    main()