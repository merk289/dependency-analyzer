import argparse
import json
import sys
from pathlib import Path

from dependency_analyzer import DependencyAnalyzer
from graph_io import load_graph


def main() -> int:
    parser = argparse.ArgumentParser(description="Анализ зависимостей проекта")
    parser.add_argument("file", type=Path, help="Файл зависимостей в UTF-8")
    parser.add_argument("start", help="Начальный компонент для BFS и DFS")
    parser.add_argument("--svg", type=Path, help="Сохранить граф в формате SVG")
    args = parser.parse_args()

    try:
        graph = load_graph(args.file)
        analyzer = DependencyAnalyzer(graph)
        levels = analyzer.find_dependencies_bfs(args.start)
        dependencies = analyzer.find_dependencies_dfs(args.start)
        order = graph.get_topological_order()
        path = []
        if order is None:
            print("Обнаружен цикл")
        else:
            print("Топологическая сортировка:", json.dumps(order, ensure_ascii=False))
            path, weight = analyzer.critical_path()
            print(f"Критический путь: {' → '.join(path)} (вес {weight:g})")
        print(f"BFS для {args.start}:", json.dumps(levels, ensure_ascii=False))
        print(f"DFS для {args.start}: {{{', '.join(sorted(dependencies))}}}")

        if args.svg:
            if args.svg.resolve() == args.file.resolve():
                parser.error("Для SVG укажите отдельный файл")
            from visualization import save_svg

            save_svg(graph, path, args.svg)
            print(f"Граф сохранён в {args.svg}")
        return int(order is None)
    except ImportError:
        parser.error("Для визуализации выполните python -m pip install -r requirements.txt")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
