import json
from pathlib import Path


class DataLoadError(Exception):
    """知识文件读取或解析失败。"""


def read_json(path):
    """
    读取一个JSON文件。
    """

    path = Path(path)

    try:
        with path.open(
            "r",
            encoding="utf-8"
        ) as file:
            return json.load(file)

    except FileNotFoundError as error:
        raise DataLoadError(
            f"知识文件不存在：{path}"
        ) from error

    except json.JSONDecodeError as error:
        raise DataLoadError(
            f"JSON格式错误：{path}，"
            f"第{error.lineno}行第{error.colno}列"
        ) from error


def load_manifest(manifest_path):
    """
    根据manifest加载并合并全部知识模块。
    """

    manifest_path = Path(manifest_path)
    manifest = read_json(manifest_path)

    if manifest.get("schema_version") != "0.2":
        raise DataLoadError(
            "manifest版本必须为0.2"
        )

    modules = manifest.get("modules")

    if not isinstance(modules, list):
        raise DataLoadError(
            "manifest.modules必须是列表"
        )

    merged = {
        "schema_version": "0.2",
        "anchors": [],
        "traces": []
    }

    for relative_path in modules:

        if not isinstance(relative_path, str):
            raise DataLoadError(
                "manifest中的模块路径必须是字符串"
            )

        module_path = (
            manifest_path.parent / relative_path
        )

        module = read_json(module_path)

        if module.get("schema_version") != "0.2":
            raise DataLoadError(
                f"模块版本错误：{module_path}"
            )

        if not module.get("module_id"):
            raise DataLoadError(
                f"模块缺少module_id：{module_path}"
            )

        anchors = module.get("anchors", [])
        traces = module.get("traces", [])

        if not isinstance(anchors, list):
            raise DataLoadError(
                f"anchors必须是列表：{module_path}"
            )

        if not isinstance(traces, list):
            raise DataLoadError(
                f"traces必须是列表：{module_path}"
            )

        merged["anchors"].extend(anchors)
        merged["traces"].extend(traces)

    return merged