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