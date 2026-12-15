#!/usr/bin/env python3
"""Генерация Graphviz DOT и рендеринг в SVG."""

import subprocess
from typing import Tuple

from graph import Graph


def graph_to_dot(g: Graph, rankdir: str = "LR") -> str:
    """Возвращает текст графа в формате Graphviz DOT."""
    lines = [f"digraph dependencies {{", f"  rankdir={rankdir};"]
    for node in g.nodes():
        safe = node.replace("\"", "\\\"")
        lines.append(f"  \"{safe}\";")
    for src in g.nodes():
        for dst in g.neighbors(src):
            s = src.replace("\"", "\\\"")
            d = dst.replace("\"", "\\\"")
            lines.append(f"  \"{s}\" -> \"{d}\";")
    lines.append("}")
    return "\n".join(lines)


def render_svg(dot_text: str, svg_path: str) -> Tuple[bool, str]:
    """Рендерит DOT в SVG через Graphviz dot. Возвращает (ok, сообщение)."""
    try:
        proc = subprocess.run(
            ["dot", "-Tsvg", "-o", svg_path],
            input=dot_text.encode("utf-8"),
            capture_output=True,
            timeout=30,
        )
    except FileNotFoundError:
        return False, "Graphviz dot не найден в PATH"
    except subprocess.TimeoutExpired:
        return False, "Graphviz dot: таймаут"
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace")
        return False, f"Graphviz dot ошибка: {err.strip()}"
    return True, "OK"
