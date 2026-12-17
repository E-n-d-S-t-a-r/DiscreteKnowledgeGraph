from urllib.parse import quote

import requests

from backend.errors import KnowledgeGraphError


class APIClient:

    def __init__(
        self,
        base_url="http://127.0.0.1:8000"
    ):

        self.base_url = base_url.rstrip("/")

    def _get(self, path, params=None):

        try:

            response = requests.get(
                self.base_url + path,
                params=params,
                timeout=5
            )

        except requests.RequestException as error:

            raise KnowledgeGraphError(
                "无法连接后端服务器"
            ) from error

        try:

            payload = response.json()

        except ValueError as error:

            raise KnowledgeGraphError(
                "后端返回了无效响应"
            ) from error

        # 兼容L6中HTTPException的detail包装
        if not response.ok:

            detail = payload.get(
                "detail",
                payload
            )

            if isinstance(detail, dict):

                error = detail.get("error")

                if isinstance(error, dict):

                    raise KnowledgeGraphError(
                        error.get(
                            "message",
                            "后端请求失败"
                        )
                    )

            raise KnowledgeGraphError(
                f"请求失败：HTTP "
                f"{response.status_code}"
            )

        if payload.get("error"):

            raise KnowledgeGraphError(
                payload["error"]["message"]
            )

        return payload["data"]

    def get_graph(self):

        return self._get("/graph")

    def get_anchor(self, anchor_id):

        anchor_id = quote(
            anchor_id,
            safe=""
        )

        return self._get(
            f"/anchors/{anchor_id}"
        )

    def get_neighbors(
        self,
        anchor_id,
        relation=None
    ):

        anchor_id = quote(
            anchor_id,
            safe=""
        )

        data = self._get(
            f"/anchors/{anchor_id}/neighbors",
            params={"relation": relation}
        )

        return data["items"]

    def get_prerequisites(
        self,
        anchor_id
    ):

        anchor_id = quote(
            anchor_id,
            safe=""
        )

        data = self._get(
            f"/anchors/{anchor_id}/prerequisites"
        )

        return data["items"]

    def learning_order(self, anchor_id):

        anchor_id = quote(
            anchor_id,
            safe=""
        )

        data = self._get(
            f"/anchors/{anchor_id}/learning-order"
        )

        return data["items"]

    def search(self, keyword):

        data = self._get(
            "/search",
            params={"keyword": keyword}
        )

        return data["items"]

    def find_path(
        self,
        source,
        target,
        relation=None
    ):

        data = self._get(
            "/path",
            params={
                "source": source,
                "target": target,
                "relation": relation
            }
        )

        return data["path"]