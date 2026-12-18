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

    if manifest.get("schema_version") != "0.3":
        raise DataLoadError(
            "manifest版本必须为0.3"
        )

    modules = manifest.get("modules")

    if not isinstance(modules, list):
        raise DataLoadError(
            "manifest.modules必须是列表"
        )

    merged = {
        "schema_version": "0.3",
        "anchors": [],
        "traces": []
    }

    for relative_path in modules:

        if not isinstance(relative_path, str):
            raise DataLoadError(
                "manifest中的模块路径必须是字符串"
            )

        module_path = resolve_data_path(
            manifest_path.parent,
            relative_path
        )

        module = read_json(module_path)

        if module.get("schema_version") != "0.3":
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

        for anchor in anchors:
            resolved = resolve_anchor_content(
                anchor,
                manifest_path.parent
            )
            merged["anchors"].append(resolved)

        merged["traces"].extend(traces)

    return merged

def resolve_data_path(data_dir, relative_path):
    """
    将相对路径转换为data目录中的安全路径。
    """

    if not isinstance(relative_path, str):
        raise DataLoadError("文件路径必须是字符串")

    root = Path(data_dir).resolve()

    relative = Path(relative_path)

    if relative.is_absolute():
        raise DataLoadError("不允许使用绝对路径")

    target = (root / relative).resolve()

    try:
        target.relative_to(root)

    except ValueError as error:
        raise DataLoadError(
            f"文件路径超出data目录：{relative_path}"
        ) from error

    return target


def resolve_anchor_content(anchor, data_dir):

    if not isinstance(anchor, dict):
        raise DataLoadError("锚点必须是对象")

    result = dict(anchor)

    if "content_file" not in result:
        return result

    if "content" in result:
        raise DataLoadError(
            "content与content_file不能同时存在"
        )

    path = resolve_data_path(
        data_dir,
        result["content_file"]
    )

    if path.suffix.lower() != ".md":
        raise DataLoadError(
            f"正文文件必须是Markdown：{path}"
        )

    try:

        result["content"] = path.read_text(
            encoding="utf-8"
        )

    except (OSError, UnicodeError) as error:

        raise DataLoadError(
            f"无法读取锚点正文："
            f"{result.get('id')}，{path}"
        ) from error

    del result["content_file"]

    return result