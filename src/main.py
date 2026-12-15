#!/usr/bin/env python3
"""CLI-утилита для визуализации графа зависимостей (Этап 5)."""

import argparse
import json
import os
import sys

import dot
import graph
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
    parser.add_argument(
        "--reverse",
        choices=["true", "false"],
        default="false",
        help="Вывод обратных зависимостей",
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
    print(f"reverse: {args.reverse}")
    print(f"filter: {args.filter}")


def load_test_repo(path):
    """Загружает тестовый репозиторий (JSON: пакет -> зависимости)."""
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Тестовый репозиторий не найден: {path}"
        )
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_graph_from_test(repo, package, filter_substr=""):
    """Строит граф из тестового репозитория с фильтром."""
    g = graph.Graph()
    if package not in repo:
        raise ValueError(
            f"Пакет {package} не найден в тестовом репозитории"
        )
    stack = [package]
    seen = set()
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        for d in repo.get(cur, []):
            if filter_substr and filter_substr in d:
                continue
            g.add_edge(cur, d)
            if d not in seen:
                stack.append(d)
    return g


def build_graph_from_nuget(url, package, version, filter_substr):
    """Рекурсивно строит граф зависимостей из NuGet (BFS)."""
    g = graph.Graph()
    reg_base = nuget_client.get_registration_base(url)
    visited = set()
    queue = [package]
    while queue:
        cur = queue.pop(0)
        if cur in visited:
            continue
        if filter_substr and filter_substr in cur:
            continue
        visited.add(cur)
        try:
            deps = nuget_client.get_direct_dependencies(
                reg_base, cur, version
            )
        except nuget_client.NuGetError:
            deps = []
        for dep_id, _range in deps:
            g.add_edge(cur, dep_id)
            if dep_id not in visited:
                queue.append(dep_id)
    return g


def print_ascii_tree(g, root, filter_substr=""):
    """Печатает ASCII-дерево (циклы и повторы различаются)."""
    path_stack = set()
    printed = set()

    def rec(node, prefix):
        """Рекурсивно печатает поддерево."""
        if filter_substr and filter_substr in node:
            return
        if node in path_stack:
            print(f"{prefix}{node} (cycle)")
            return
        if node in printed:
            print(f"{prefix}{node} (seen)")
            return
        printed.add(node)
        path_stack.add(node)
        print(f"{prefix}{node}")
        for nb in g.neighbors(node):
            rec(nb, prefix + "  ")
        path_stack.discard(node)

    rec(root, "")


def save_graph(g, output_path):
    """Сохраняет DOT и пытается отрендерить SVG."""
    dot_text = dot.graph_to_dot(g)
    dot_path = output_path + ".dot"
    with open(dot_path, "w", encoding="utf-8") as f:
        f.write(dot_text)
    print(f"DOT сохранён: {dot_path}")
    ok, msg = dot.render_svg(dot_text, output_path)
    if ok:
        print(f"SVG сохранён: {output_path}")
    else:
        print(f"SVG не создан: {msg}", file=sys.stderr)
    return ok


def run_stage3(args):
    """Строит граф зависимостей и выводит его."""
    try:
        if args.test_mode == "true":
            repo = load_test_repo(args.repo)
            g = build_graph_from_test(repo, args.package, args.filter)
        else:
            g = build_graph_from_nuget(
                args.repo, args.package, args.version, args.filter
            )
    except (FileNotFoundError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    except nuget_client.NuGetError as exc:
        print(f"Ошибка NuGet: {exc}", file=sys.stderr)
        return 1
    print("=== Граф зависимостей ===")
    print(f"Узлов: {len(g.nodes())}")
    print(f"Циклы: {g.has_cycle()}")
    if args.reverse == "true":
        print("=== Обратные зависимости ===")
        for n in g.reverse_bfs(args.package, args.filter):
            print(n)
        return 0
    if args.ascii == "true":
        print("=== ASCII-дерево ===")
        print_ascii_tree(g, args.package, args.filter)
    else:
        print("=== Узлы ===")
        for n in g.nodes():
            print(n)
        print("=== Рёбра ===")
        for e in g.bfs_edges(args.package, args.filter):
            print(f"{e[0]} -> {e[1]}")
    save_graph(g, args.output)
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
    return run_stage3(args)


if __name__ == "__main__":
    sys.exit(main())
