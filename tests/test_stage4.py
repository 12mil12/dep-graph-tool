#!/usr/bin/env python3
"""Тесты для Этапа 4."""

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "src")
)

import graph


class TestReverse(unittest.TestCase):
    """Тесты обратных зависимостей."""

    def test_reverse_simple(self):
        """Обратные зависимости в цепочке A->B->C."""
        g = graph.Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        rev = g.reverse_bfs("C")
        self.assertEqual(set(rev), {"A", "B", "C"})

    def test_reverse_root(self):
        """У корня нет обратных зависимостей."""
        g = graph.Graph()
        g.add_edge("A", "B")
        rev = g.reverse_bfs("A")
        self.assertEqual(rev, ["A"])

    def test_reverse_cycle(self):
        """Обратные зависимости с циклом."""
        g = graph.Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "A")
        rev = g.reverse_bfs("A")
        self.assertEqual(set(rev), {"A", "B"})

    def test_reverse_filter(self):
        """Фильтр в обратных зависимостях."""
        g = graph.Graph()
        g.add_edge("A", "B")
        g.add_edge("B", "C")
        rev = g.reverse_bfs("C", filter_substr="B")
        self.assertNotIn("B", rev)


if __name__ == "__main__":
    unittest.main()
