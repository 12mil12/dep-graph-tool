#!/usr/bin/env python3
"""Тесты для Этапа 5."""

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "src")
)

import dot
import graph


class TestDot(unittest.TestCase):
    """Тесты генерации DOT."""

    def test_graph_to_dot(self):
        """DOT содержит узлы и рёбра."""
        g = graph.Graph()
        g.add_edge("A", "B")
        text = dot.graph_to_dot(g)
        self.assertIn("digraph dependencies", text)
        self.assertIn("\"A\" -> \"B\"", text)

    def test_dot_escapes(self):
        """Экранирование кавычек в именах."""
        g = graph.Graph()
        g.add_edge("A\"B", "C")
        text = dot.graph_to_dot(g)
        self.assertIn("A\\\"B", text)


if __name__ == "__main__":
    unittest.main()
