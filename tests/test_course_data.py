"""Read-only checks against the published course, independent of Neo4j."""
import json
import unittest
from itertools import combinations, pairwise
from pathlib import Path

import networkx as nx

from backend.graph_builder import build_graph
from backend.loader import load_manifest
from backend.service import KnowledgeService
from backend.validator import validate_graph

DATA = Path(__file__).resolve().parents[1] / "data"
ROOT = "course.LiSanShuXue"
SECTIONS = {
    "ShuLiLuoJi": {1: 7, 2: 4},
    "JiHeLun": {3: 10},
    "HanShu": {4: 6},
    "TuLun": {7: 8},
}


def read_json(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


class CourseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_manifest(DATA / "manifest.json")
        validate_graph(cls.data)
        cls.service = KnowledgeService(build_graph(cls.data))
        cls.nodes = {a["id"]: a for a in cls.data["anchors"]}

    def edges(self, relation):
        return nx.DiGraph(
            (t["source"], t["target"])
            for t in self.data["traces"] if t["relation"] == relation
        )

    def test_course_navigation(self):
        tree = self.edges("contains")
        self.assertEqual(set(tree.successors(ROOT)), {f"{s}.{s}" for s in SECTIONS})
        self.assertEqual(nx.descendants(tree, ROOT), self.nodes.keys() - {ROOT})
        self.assertTrue(nx.is_arborescence(tree))
        for module, chapters in SECTIONS.items():
            expected = {
                f"{chapter}.{i}" for chapter, count in chapters.items()
                for i in range(1, count + 1)
            }
            sections = []
            for key in nx.descendants(tree, f"{module}.{module}"):
                node = self.nodes[key]
                self.assertTrue(key.startswith(module + "."))
                self.assertRegex(node["metadata"]["source_ref"], r"^武波等《离散数学》第2版，第.+页$")
                if node["type"] == "teleport":
                    self.assertGreater(tree.out_degree(key), 0)
                    if "elective" in node["metadata"]:
                        sections.append(node["metadata"]["section"])
                else:
                    parent = self.nodes[next(tree.predecessors(key))]
                    for field in ("chapter", "section"):
                        self.assertEqual(node["metadata"][field], parent["metadata"][field], key)
                    self.assertIn(node["metadata"]["section"], expected)
            self.assertCountEqual(sections, expected)

    def test_markdown_files(self):
        paths = set()
        for module in SECTIONS:
            for a in read_json(f"modules/{module}.json")["anchors"]:
                if a["type"] != "content":
                    continue
                key = a["id"]
                path = "content/" + key.replace(".", "/") + ".md"
                self.assertEqual(a["content_file"], path)
                paths.add(path)
                body = self.nodes[key]["content"]
                self.assertTrue(body.startswith("## "), key)
                self.assertNotRegex(body, r"(?m)^# |^## 知识来源|待核实|复习笔记")
                self.assertIn("第" + a["metadata"]["section"] + "节", a["metadata"]["source_ref"])
        self.assertEqual(paths, {p.relative_to(DATA).as_posix() for p in DATA.glob("content/*/*.md")})

    def test_crosslinks(self):
        links = read_json("crosslink.json")
        self.assertEqual(links["anchors"], [])
        self.assertEqual(read_json("manifest.json")["modules"][-1], "crosslink.json")
        pairs = set()
        links_in_graph = []
        for t in self.data["traces"]:
            src, dst = (t[k].split(".")[0] for k in ("source", "target"))
            if src == dst or t["source"] == ROOT:
                continue
            self.assertIn(t["relation"], {"prerequisite", "related"})
            pairs.add(frozenset((src, dst)))
            links_in_graph.append(t)
        self.assertEqual(links_in_graph, links["traces"])
        self.assertEqual(pairs, {frozenset(p) for p in combinations(SECTIONS, 2)})

    def test_learning_paths(self):
        graph = self.edges("prerequisite")
        self.assertEqual(set(graph.edges), set(nx.transitive_reduction(graph).edges))
        paths = [
            ("JiHeLun.ErYuanGuanXiDingYi", "HanShu.HanShuDeDingYi",
             "HanShu.TeShuHanShuLei", "TuLun.TuDeTongGou"),
            ("JiHeLun.BiBaoYuZuiXiaoXing", "JiHeLun.ChuanDiBiBao", "TuLun.KeDaJuZhen"),
            ("TuLun.TuDeDingYi", "TuLun.LianTongTu", "TuLun.Shu", "TuLun.ShengChengShu"),
        ]
        for path in paths:
            order = self.service.learning_order(path[-1])
            for a, b in pairwise(path):
                self.assertIsNotNone(self.service.find_path(a, b, "prerequisite"), (a, b))
                self.assertLess(order.index(a), order.index(b))
