#!/usr/bin/env python3
"""Тесты для Этапа 2 (обновлены под Этап 3)."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "src")
)

import main


class TestStage2(unittest.TestCase):
    """Тесты Этапа 2."""

    def test_load_test_repo(self):
        """Проверяет загрузку тестового репозитория."""
        data = {"A": ["B"], "B": []}
        with tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump(data, f)
            path = f.name
        try:
            loaded = main.load_test_repo(path)
            self.assertEqual(loaded["A"], ["B"])
        finally:
            os.unlink(path)

    def test_test_mode_graph(self):
        """Проверяет построение графа в тестовом режиме."""
        args = main.parse_args([
            "--package", "A",
            "--repo", "test_repo.json",
            "--test-mode", "true",
        ])
        rc = main.run_stage3(args)
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
