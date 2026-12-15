#!/usr/bin/env python3
"""Граф зависимостей и обход BFS с рекурсией."""

from typing import Dict, List, Set


class Graph:
    """Ориентированный граф зависимостей."""

    def __init__(self):
        """Инициализирует пустой граф."""
        self.adj: Dict[str, List[str]] = {}

    def add_edge(self, src: str, dst: str) -> None:
        """Добавляет ребро src -> dst."""
        if src not in self.adj:
            self.adj[src] = []
        if dst not in self.adj[src]:
            self.adj[src].append(dst)
        if dst not in self.adj:
            self.adj[dst] = []

    def nodes(self) -> List[str]:
        """Возвращает список всех узлов."""
        return list(self.adj.keys())

    def neighbors(self, node: str) -> List[str]:
        """Возвращает соседей узла."""
        return list(self.adj.get(node, []))

    def bfs_recursive(
        self, start: str, filter_substr: str = ""
    ) -> List[str]:
        """BFS с рекурсией: обход по уровням с фильтром и циклами."""
        visited: Set[str] = set()
        order: List[str] = []

        def visit_level(level: List[str]) -> None:
            """Обрабатывает один уровень BFS рекурсивно."""
            next_level: List[str] = []
            for node in level:
                if node in visited:
                    continue
                if filter_substr and filter_substr in node:
                    continue
                visited.add(node)
                order.append(node)
                for nb in self.neighbors(node):
                    if nb not in visited:
                        next_level.append(nb)
            if next_level:
                visit_level(next_level)

        if start in self.adj:
            visit_level([start])
        return order

    def reverse_bfs(
        self, start: str, filter_substr: str = ""
    ) -> List[str]:
        """BFS с рекурсией по обратным рёбрам: кто зависит."""
        rev: Dict[str, List[str]] = {n: [] for n in self.adj}
        for src, dsts in self.adj.items():
            for dst in dsts:
                rev.setdefault(dst, []).append(src)
        visited: Set[str] = set()
        order: List[str] = []

        def visit_level(level: List[str]) -> None:
            """Уровень обратного BFS."""
            next_level: List[str] = []
            for node in level:
                if node in visited:
                    continue
                if filter_substr and filter_substr in node:
                    continue
                visited.add(node)
                order.append(node)
                for nb in rev.get(node, []):
                    if nb not in visited:
                        next_level.append(nb)
            if next_level:
                visit_level(next_level)

        if start in self.adj or start in rev:
            visit_level([start])
        return order

    def bfs_edges(
        self, start: str, filter_substr: str = ""
    ) -> List[tuple]:
        """Возвращает рёбра графа, достижимые из start (BFS)."""
        visited: Set[str] = set()
        edges: List[tuple] = []

        def visit_level(level: List[str]) -> None:
            """Обрабатывает уровень и собирает рёбра."""
            next_level: List[str] = []
            for node in level:
                if node in visited:
                    continue
                if filter_substr and filter_substr in node:
                    continue
                visited.add(node)
                for nb in self.neighbors(node):
                    if filter_substr and filter_substr in nb:
                        continue
                    edges.append((node, nb))
                    if nb not in visited:
                        next_level.append(nb)
            if next_level:
                visit_level(next_level)

        if start in self.adj:
            visit_level([start])
        return edges

    def has_cycle(self) -> bool:
        """Проверяет наличие цикла в графе (DFS с цветами)."""
        color: Dict[str, int] = {}

        def dfs(node: str) -> bool:
            """DFS-проверка цикла."""
            color[node] = 1
            for nb in self.neighbors(node):
                if color.get(nb, 0) == 1:
                    return True
                if color.get(nb, 0) == 0 and dfs(nb):
                    return True
            color[node] = 2
            return False

        for n in self.nodes():
            if color.get(n, 0) == 0:
                if dfs(n):
                    return True
        return False
