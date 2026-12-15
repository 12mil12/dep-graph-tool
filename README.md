# Dependency Graph Visualization Tool

Инструмент визуализации графа зависимостей для менеджера пакетов NuGet.

## Требования
- Python 3.10+
- Graphviz (будет использоваться на этапе 5)

## Запуск
.\run.ps1 -package Newtonsoft.Json -repo https://api.nuget.org/v3/index.json -testMode false -version 13.0.1 -output graph.svg -ascii true -filter System

## Параметры
- --package — имя анализируемого пакета
- --repo — URL репозитория или путь к тестовому репозиторию
- --test-mode — режим работы с тестовым репозиторием (true/false)
- --version — версия пакета
- --output — имя файла с изображением графа
- --ascii — режим вывода зависимостей в формате ASCII-дерева (true/false)
- --filter — подстрока для фильтрации пакетов

## Тесты
py -m unittest discover -s tests
## Этап 4: Обратные зависимости

- Флаг --reverse true — вывод пакетов, которые зависят от заданного.
- Используется BFS с рекурсией по обратным рёбрам (Graph.reverse_bfs).
- Фильтр --filter применяется и к обратным зависимостям.

### Пример
py src\main.py --package D --repo test_repo.json --test-mode true --reverse true

## Этап 5: Визуализация

- Генерация DOT (Graphviz) и рендеринг SVG через `dot -Tsvg`.
- Если `--ascii true` — вывод ASCII-дерева.
- `--output` задаёт путь к SVG; рядом сохраняется `.dot`.
- Требуется Graphviz (`dot` в PATH) для SVG; без него сохраняется только DOT.

### Примеры (три пакета)
py src\main.py --package A --repo test_repo.json --test-mode true --ascii true --output graph_A.svg
py src\main.py --package A --repo test_repo_cycle.json --test-mode true --ascii true --output graph_cycle.svg
py src\main.py --package Microsoft.Extensions.Logging --repo https://api.nuget.org/v3/index.json --test-mode false --version 8.0.0 --ascii true --output graph_nuget.svg

### Сравнение со штатными инструментами NuGet
Штатные инструменты (`dotnet list package --include-transitive` и веб-интерфейс nuget.org) показывают
прямые и транзитивные зависимости с учётом target framework. Наш инструмент объединяет
зависимости всех групп target framework и дедуплицирует по id, поэтому количество узлов может
быть больше, а рёбра — включать зависимости, специфичные для других framework.
Для тестового режима сравнение проводится с ручной моделью графа (test_repo*.json).

### Сравнение с dotnet list package --include-transitive

| Аспект | Наш инструмент | dotnet list package --include-transitive |
|---|---|---|
| Источник | NuGet V3 registration API | MSBuild / dotnet CLI |
| Target framework | Объединяет все dependencyGroups | Отдельно по каждому TFM |
| Дубликаты | Дедуплицирует по id | Показывает отдельно по TFM |
| Версии | Диапазоны из catalogEntry | Разрешённые версии |
| Визуализация | DOT/SVG, ASCII-дерево | Табличный вывод |

Расхождения: наш граф может содержать больше узлов за счёт зависимостей
для всех TFM (например, Microsoft.Bcl.AsyncInterfaces и System.ValueTuple),
а версии указываются диапазонами, а не разрешёнными значениями.
Это объясняется тем, что инструмент работает с метаданными registration API.
