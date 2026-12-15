#!/usr/bin/env python3
"""Тесты для Этапа 3."""

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "src")
)

import graph


class TestGraph(unittest.TestCase):
    """Тесты графа и BFS."""

    def test_bfs_simple(self):
        """BFS без цикла."""
        g = graph.Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        order = g.bfs_recursive("A")
        self.assertEqual(order, ["A", "B", "C"])

    def test_bfs_cycle(self):
        """BFS с циклом не зацикливается."""
        g = graph.Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "A")
        order = g.bfs_recursive("A")
        self.assertEqual(set(order), {"A", "B"})

    def test_filter(self):
        """Фильтр исключает узлы с подстрокой."""
        g = graph.Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        order = g.bfs_recursive("A", filter_substr="B")
        self.assertNotIn("B", order)

    def test_has_cycle(self):
        """Обнаружение цикла."""
        g = graph.Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "A")
        self.assertTrue(g.has_cycle())
        g2 = graph.Graph()
        g2.add_edge("A", "B")
        self.assertFalse(g2.has_cycle())


if __name__ == "__main__":
    unittest.main()
