
import unittest
from pathlib import Path

from engine import (
    load_graph,
    build_graph,
    get_anchor,
    get_outgoing_traces,
    get_incoming_traces
)


class GraphTest(unittest.TestCase):

    def setUp(self):
        base_dir = Path(__file__).resolve().parent.parent

        self.data = load_graph(
            base_dir / "data" / "graph.json"
        )

        self.G = build_graph(self.data)

    def test_node_count(self):
        self.assertEqual(
            self.G.number_of_nodes(), 5
        )

    def test_edge_count(self):
        self.assertEqual(
            self.G.number_of_edges(), 7
        )

    def test_anchor_content(self):
        anchor = get_anchor(self.G, "tree")
        self.assertEqual(anchor["name"], "树")

    def test_outgoing(self):
        traces = get_outgoing_traces(
            self.G, "graph"
        )
        self.assertEqual(len(traces), 2)

    def test_incoming(self):
        traces = get_incoming_traces(
            self.G, "tree"
        )
        self.assertEqual(len(traces), 3)

    def test_degree_theorem(self):
        self.assertEqual(
            sum(dict(self.G.in_degree()).values()),
            self.G.number_of_edges()
        )

        self.assertEqual(
            sum(dict(self.G.out_degree()).values()),
            self.G.number_of_edges()
        )

    def test_missing_anchor(self):
        with self.assertRaises(KeyError):
            get_anchor(self.G, "unknown")


if __name__ == "__main__":
    unittest.main()
