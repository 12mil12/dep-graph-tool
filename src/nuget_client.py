#!/usr/bin/env python3
"""Клиент NuGet V3 API для получения прямых зависимостей пакета."""

import json
import urllib.request
from typing import List, Tuple

TIMEOUT = 30
REGISTRATION_TYPE = "RegistrationsBaseUrl"


class NuGetError(Exception):
    """Ошибка при работе с NuGet API."""


def _http_get_json(url: str) -> dict:
    """Выполняет GET-запрос и возвращает JSON."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "dep-graph-tool/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            data = resp.read()
    except Exception as exc:
        raise NuGetError(
            f"Не удалось получить {url}: {exc}"
        ) from exc
    try:
        return json.loads(data.decode("utf-8"))
    except Exception as exc:
        raise NuGetError(
            f"Некорректный JSON от {url}: {exc}"
        ) from exc


def get_registration_base(service_index_url: str) -> str:
    """Находит RegistrationsBaseUrl в service index."""
    index = _http_get_json(service_index_url)
    resources = index.get("resources", [])
    for res in resources:
        if res.get("@type") == REGISTRATION_TYPE:
            return res["@id"].rstrip("/")
    raise NuGetError(
        f"В service index {service_index_url} нет {REGISTRATION_TYPE}"
    )


def get_package_versions(reg_base: str, package: str) -> List[str]:
    """Возвращает список версий пакета."""
    url = f"{reg_base}/{package.lower()}/index.json"
    data = _http_get_json(url)
    versions = []
    for item in data.get("items", []):
        for leaf in item.get("items", []):
            entry = leaf.get("catalogEntry", {})
            ver = entry.get("version")
            if ver:
                versions.append(ver)
    return versions


def get_direct_dependencies(
    reg_base: str, package: str, version: str
) -> List[Tuple[str, str]]:
    """Возвращает прямые зависимости (id, range) без дублей."""
    url = f"{reg_base}/{package.lower()}/index.json"
    data = _http_get_json(url)
    for item in data.get("items", []):
        for leaf in item.get("items", []):
            entry = leaf.get("catalogEntry", {})
            if entry.get("version") == version:
                groups = entry.get("dependencyGroups", [])
                deps = []
                seen = set()
                for g in groups:
                    for d in g.get("dependencies", []):
                        dep_id = d.get("id", "")
                        if dep_id and dep_id not in seen:
                            seen.add(dep_id)
                            deps.append(
                                (dep_id, d.get("range", ""))
                            )
                return deps
    raise NuGetError(
        f"Версия {version} пакета {package} не найдена"
    )


def fetch_direct_dependencies(
    service_index_url: str, package: str, version: str
) -> List[Tuple[str, str]]:
    """Полный цикл: service index -> reg base -> прямые зависимости."""
    reg_base = get_registration_base(service_index_url)
    return get_direct_dependencies(reg_base, package, version)
