import re
from pathlib import Path

from dependency_graph import DependencyGraph


def load_graph(path: Path) -> DependencyGraph:
    graph = DependencyGraph()
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            normalized = re.sub(r"\s+зависит\s+от\b", ":", line.strip(), count=1)
            source, _, dependencies = normalized.partition(":")
            source = source.strip()
            if any(char in source for char in ",()"):
                raise ValueError("Некорректное имя компонента")
            graph.add_component(source)
            if not dependencies.strip():
                if normalized != line.strip():
                    raise ValueError("Не указаны зависимости")
                continue
            for item in re.split(r",|\s+и\s+", dependencies):
                match = re.fullmatch(r"([^():]+?)(?:\s*\(([^()]+)\))?", item.strip())
                if not match:
                    raise ValueError("Некорректная запись зависимости")
                name, weight = match.groups()
                try:
                    value = float(weight or 1)
                except ValueError:
                    raise ValueError(f"Некорректный вес «{weight}»") from None
                graph.add_dependency(source, name.strip(), value)
        except ValueError as error:
            raise ValueError(f"Строка {number}. {error}") from error
    return graph
