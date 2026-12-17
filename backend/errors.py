class KnowledgeGraphError(Exception):
    """所有知识图谱业务错误的基类。"""


class AnchorNotFoundError(KnowledgeGraphError):
    """锚点不存在。"""


class InvalidRelationError(KnowledgeGraphError):
    """关系类型不存在或不允许使用。"""


class PrerequisiteCycleError(KnowledgeGraphError):
    """前置关系存在循环。"""


class RepositoryUnavailableError(KnowledgeGraphError):
    """底层数据存储不可用。"""