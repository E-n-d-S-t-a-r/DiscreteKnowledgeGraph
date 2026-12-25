"""Exercise the read-only viewer without a Neo4j instance or a browser."""

import json
import os
import sys
import unittest
from types import SimpleNamespace
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
from unittest.mock import Mock, patch

from backend.bootstrap import create_service, resolve_source
from backend.graph_builder import build_graph
from backend.service import KnowledgeService
from frontend.__main__ import Viewer


class SourceTests(unittest.TestCase):
    def test_source_priority(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(resolve_source(), "json")
            os.environ["KG_SOURCE"] = "neo4j"
            self.assertEqual(resolve_source(), "neo4j")
            self.assertEqual(resolve_source("json"), "json")
            with self.assertRaises(ValueError):
                resolve_source("other")

    def test_snapshot_never_falls_back_to_manifest(self):
        snapshot = Mock(return_value={
            "schema_version": "0.3",
            "anchors": [{"id": "course.LiSanShuXue", "name": "离散数学",
                         "type": "teleport", "metadata": {"source_ref": "课程大纲"}}],
            "traces": [],
        })
        repository = SimpleNamespace(load_snapshot=snapshot)
        with patch.dict(sys.modules, {"backend.repository": repository}), \
                patch("backend.bootstrap.load_manifest") as manifest, \
                patch.dict(os.environ, KG_SOURCE="json"):
            root = create_service("neo4j").get_anchor("course.LiSanShuXue")
            self.assertEqual(root["metadata"]["source_ref"], "课程大纲")
            snapshot.side_effect = RuntimeError("offline")
            with self.assertRaisesRegex(RuntimeError, "offline"):
                create_service("neo4j")
            manifest.assert_not_called()


class ViewerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = {
            "schema_version": "0.3",
            "anchors": [
                {"id": "A.x", "type": "content", "name": "甲", "content": "$x$"},
                {"id": "A.y", "type": "content", "name": "乙", "content": "$y$"},
            ],
            "traces": [
                {"source": "A.x", "target": "A.y", "relation": "prerequisite"},
                {"source": "A.x", "target": "A.y", "relation": "related"},
            ],
        }
        service = KnowledgeService(build_graph(data))
        cls.service = service
        factory = patch("frontend.__main__.create_service", return_value=service)
        factory.start()
        cls.addClassCleanup(factory.stop)
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Viewer)
        cls.addClassCleanup(cls.server.server_close)
        Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.shutdown)

    def get(self, path, status=200):
        conn = HTTPConnection(*self.server.server_address, timeout=5)
        self.addCleanup(conn.close)
        conn.request("GET", path)
        response = conn.getresponse()
        self.assertEqual(response.status, status)
        data = response.read()
        if response.getheader("Content-Type").startswith("application/json"):
            return json.loads(data)
        return data.decode()

    def test_web_assets_only(self):
        self.assertIn("app.js", self.get("/"))
        self.get("/../.env", 404)
        self.get("/backend/service.py", 404)

    def test_source_for_all_queries(self):
        with patch.object(self.server, "graph_source", "neo4j", create=True), \
                patch("frontend.__main__.create_service",
                      return_value=self.service) as factory:
            self.assertEqual(self.get("/api/graph")["data_source"], "neo4j")
            self.get("/api/study?id=A.y")
            self.get("/api/path?source=A.x&target=A.y")
            self.assertEqual(factory.call_count, 3)
            for args in factory.call_args_list:
                self.assertEqual(args.args, ("neo4j",))

    def test_graph_preserves_parallel_edges_and_content(self):
        graph = self.get("/api/graph")
        self.assertEqual(len(graph["traces"]), 2)
        self.assertEqual(graph["anchors"][0]["content"], "$x$")

    def test_learning(self):
        self.assertEqual(self.get("/api/study?id=A.y"), {
            "prerequisites": ["A.x"], "order": ["A.x", "A.y"],
        })
        self.get("/api/study?id=unknown", 400)

    def test_directed_and_filtered_paths(self):
        path = "/api/path?source=A.x&target=A.y"
        self.assertEqual(self.get(path)["path"], ["A.x", "A.y"])
        self.assertIsNone(self.get(path + "&relation=contains")["path"])
        self.assertIsNone(self.get("/api/path?source=A.y&target=A.x")["path"])
        self.get(path + "&relation=bad", 400)
