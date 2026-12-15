#!/usr/bin/env python3
"""CLI-утилита для визуализации графа зависимостей пакетов (Этап 2)."""

import argparse
import json
import os
import sys

import nuget_client

DEFAULT_OUTPUT = "graph.svg"


def parse_args(argv=None):
    """Парсит аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="dep-graph-tool",
        description="Визуализация графа зависимостей пакетов",
    )
    parser.add_argument("--package", required=True, help="Имя пакета")
    parser.add_argument(
        "--repo", required=True, help="URL репозитория или путь"
    )
    parser.add_argument(
        "--test-mode",
        choices=["true", "false"],
        default="false",
        help="Режим тестового репозитория",
    )
    parser.add_argument("--version", default="latest", help="Версия пакета")
    parser.add_argument(
        "--output", default=DEFAULT_OUTPUT, help="Файл графа"
    )
    parser.add_argument(
        "--ascii",
        choices=["true", "false"],
        default="false",
        help="Вывод в ASCII-дерево",
    )
    parser.add_argument("--filter", default="", help="Подстрока фильтрации")
    return parser.parse_args(argv)


def validate_args(args):
    """Проверяет корректность аргументов."""
    errors = []
    if not args.package.strip():
        errors.append("Имя пакета не может быть пустым")
    if not args.repo.strip():
        errors.append("URL репозитория не может быть пустым")
    if not args.output.strip():
        errors.append("Имя выходного файла не может быть пустым")
    if args.test_mode == "true" and args.repo.startswith("http"):
        errors.append(
            "В тестовом режиме --repo должен быть путём к файлу"
        )
    if args.test_mode == "false" and not args.repo.startswith("http"):
        errors.append("В обычном режиме --repo должен быть URL")
    return errors


def print_params(args):
    """Выводит все параметры в формате ключ-значение."""
    print("=== Параметры запуска ===")
    print(f"package: {args.package}")
    print(f"repo: {args.repo}")
    print(f"test_mode: {args.test_mode}")
    print(f"version: {args.version}")
    print(f"output: {args.output}")
    print(f"ascii: {args.ascii}")
    print(f"filter: {args.filter}")


def load_test_repo(path):
    """Загружает тестовый репозиторий (JSON: пакет -> зависимости)."""
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Тестовый репозиторий не найден: {path}"
        )
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def print_direct_dependencies(deps):
    """Выводит прямые зависимости на экран."""
    print("=== Прямые зависимости ===")
    if not deps:
        print("(нет)")
        return
    for dep_id, dep_range in deps:
        print(f"{dep_id} {dep_range}")


def run_stage2(args):
    """Получает и выводит прямые зависимости пакета."""
    if args.test_mode == "true":
        repo = load_test_repo(args.repo)
        deps = repo.get(args.package, [])
        print_direct_dependencies([(d, "") for d in deps])
        return 0
    try:
        deps = nuget_client.fetch_direct_dependencies(
            args.repo, args.package, args.version
        )
    except nuget_client.NuGetError as exc:
        print(f"Ошибка NuGet: {exc}", file=sys.stderr)
        return 1
    print_direct_dependencies(deps)
    return 0


def main(argv=None):
    """Точка входа."""
    args = parse_args(argv)
    errors = validate_args(args)
    if errors:
        for err in errors:
            print(f"Ошибка: {err}", file=sys.stderr)
        return 1
    print_params(args)
    return run_stage2(args)


if __name__ == "__main__":
    sys.exit(main())
