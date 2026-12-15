#!/usr/bin/env python3
"""Тесты для Этапа 1."""

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "src")
)

import main


class TestStage1(unittest.TestCase):
    """Тесты Этапа 1."""

    def test_parse_args(self):
        """Проверяет парсинг аргументов."""
        args = main.parse_args([
            "--package", "A",
            "--repo", "http://x",
        ])
        self.assertEqual(args.package, "A")
        self.assertEqual(args.test_mode, "false")

    def test_validate_empty_package(self):
        """Проверяет ошибку пустого имени пакета."""
        args = main.parse_args([
            "--package", "",
            "--repo", "http://x",
        ])
        errors = main.validate_args(args)
        self.assertTrue(any("пакета" in e for e in errors))


if __name__ == "__main__":
    unittest.main()