from collections import deque
from collections.abc import Mapping
from math import isfinite
from types import MappingProxyType


class DependencyGraph:
    def __init__(self) -> None:
        self._edges: dict[str, dict[str, float]] = {}
        self._version = 0

    @property
    def version(self) -> int:
        return self._version

    @property
    def components(self) -> tuple[str, ...]:
        return tuple(self._edges)

    def add_component(self, name: str) -> None:
        if not name.strip():
            raise ValueError("Имя компонента не может быть пустым")
        if name not in self._edges:
            self._edges[name] = {}
            self._version += 1

    def add_dependency(self, source: str, target: str, weight: float = 1) -> None:
        if not isfinite(weight) or weight < 0:
            raise ValueError("Вес должен быть конечным неотрицательным числом")
        self.add_component(source)
        self.add_component(target)
        if self._edges[source].get(target) != weight:
            self._edges[source][target] = weight
            self._version += 1

    def dependencies(self, name: str) -> Mapping[str, float]:
        if name not in self._edges:
            raise ValueError(f"Неизвестный компонент «{name}»")
        return MappingProxyType(self._edges[name])

    def get_topological_order(self) -> list[str] | None:
        remaining = {name: len(deps) for name, deps in self._edges.items()}
        dependents = {name: [] for name in self._edges}
        for name, deps in self._edges.items():
            for dependency in deps:
                dependents[dependency].append(name)

        ready = deque(name for name, count in remaining.items() if count == 0)
        order = []
        while ready:
            component = ready.popleft()
            order.append(component)
            for name in dependents[component]:
                remaining[name] -= 1
                if remaining[name] == 0:
                    ready.append(name)
        return order if len(order) == len(self._edges) else None

    def is_acyclic(self) -> bool:
        return self.get_topological_order() is not None
