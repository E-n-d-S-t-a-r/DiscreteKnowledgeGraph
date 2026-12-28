"""Run the local, read-only graph viewer with python -m frontend."""

import argparse
import json
import logging
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from backend.bootstrap import create_service, resolve_source
from backend.errors import KnowledgeGraphError
from backend.loader import DataLoadError
from backend.validator import GraphValidationError, validate_graph
from backend.graph_builder import build_graph
from backend.service import KnowledgeService


WEB = Path(__file__).with_name("web")
TYPES = {
    ".html": "text/html",
    ".css": "text/css",
    ".js": "text/javascript",
    ".svg": "image/svg+xml",
    ".txt": "text/plain",
}
ASSETS = {"/" + f.name: f for f in WEB.iterdir() if f.suffix in TYPES and f.is_file()}
ASSETS["/"] = WEB / "index.html"


class ViewerServer(ThreadingHTTPServer):
    def server_bind(self):
        # Windows SO_REUSEADDR can let two viewers share a port.
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.allow_reuse_address = False
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class Viewer(BaseHTTPRequestHandler):
    def respond(self, status, mime, body):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-cache")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; "
            "object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def json(self, data, status=200):
        self.respond(status, "application/json", json.dumps(data, ensure_ascii=False).encode())

    def do_GET(self):
        self.query()

    def do_POST(self):
        """Validate a browser draft in memory without writing to the repository."""
        if self.headers.get_content_type() != "application/json":
            self.json({"error": "需要 JSON 草稿"}, 415)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 5 * 1024 * 1024:
                raise ValueError("草稿为空或超过 5 MB")
            draft = json.loads(self.rfile.read(length))
            validate_graph(draft)
            service = KnowledgeService(build_graph(draft))
        except (ValueError, TypeError, KeyError, RecursionError, GraphValidationError) as exc:
            self.json({"error": str(exc)}, 422)
            return
        self.query(service)

    def query(self, draft_service=None):
        url = urlsplit(self.path)
        asset = ASSETS.get(url.path)
        if asset and draft_service is None:
            self.respond(200, TYPES[asset.suffix], asset.read_bytes())
            return
        if url.path not in {"/api/graph", "/api/study", "/api/path"}:
            self.json({"error": "找不到页面"}, 404)
            return

        params = parse_qs(url.query)
        try:
            # Delegate validation, source selection and graph algorithms to the
            # same service used by the original application.
            source = getattr(self.server, "graph_source", None) or resolve_source()
            service = draft_service or create_service(source)
            if url.path == "/api/graph":
                self.json({**service.get_graph(), "data_source": "draft" if draft_service else source})
            elif url.path == "/api/study":
                anchor_id = params.get("id", [""])[0]
                self.json({
                    "prerequisites": service.get_prerequisites(anchor_id),
                    "order": service.learning_order(anchor_id),
                })
            else:
                self.json({"path": service.find_path(
                    params.get("source", [""])[0],
                    params.get("target", [""])[0],
                    params.get("relation", [None])[0],
                )})
        except KnowledgeGraphError as exc:
            self.json({"error": str(exc)}, 400)
        except (DataLoadError, GraphValidationError) as exc:
            self.json({"error": str(exc)}, 422)
        except Exception:
            logging.exception("Graph request failed")
            self.json({"error": "图谱服务不可用，请检查所选数据源、连接配置和终端日志。"}, 500)


def main():
    parser = argparse.ArgumentParser(description="离散数学知识图谱")
    parser.add_argument("--port", type=int, default=8501)
    parser.add_argument("--source", choices=("json", "neo4j"),
                        help="图谱数据源，优先于环境变量 KG_SOURCE，默认 json")
    args = parser.parse_args()
    try:
        source = resolve_source(args.source)
    except ValueError as exc:
        parser.error(str(exc))
    try:
        server = ViewerServer(("127.0.0.1", args.port), Viewer)
    except OSError as exc:
        parser.error(f"无法监听端口 {args.port}（{exc}）。若图谱已启动，请直接打开 http://127.0.0.1:{args.port}/ ；否则请释放端口后重试。")
    with server:
        server.graph_source = source
        print(f"离散数学知识图谱  http://127.0.0.1:{server.server_port}  数据源 {source}  (Ctrl+C 退出)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
