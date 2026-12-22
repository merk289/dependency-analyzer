from dependency_graph import DependencyGraph


class DependencyAnalyzer:
    def __init__(self, graph: DependencyGraph) -> None:
        self.graph = graph
        self._cache: dict[str, frozenset[str]] = {}
        self._version = graph.version

    def find_dependencies_bfs(self, start: str) -> list[list[str]]:
        levels = []
        expanded = set()
        current = [start]
        while current:
            following = {}
            for component in current:
                if component in expanded:
                    continue
                expanded.add(component)
                for dependency in self.graph.dependencies(component):
                    if dependency != start:
                        following[dependency] = None
            current = list(following)
            if current:
                levels.append(current)
        return levels

    def find_dependencies_dfs(self, start: str) -> set[str]:
        if self._version != self.graph.version:
            self._cache.clear()
            self._version = self.graph.version
        if start in self._cache:
            return set(self._cache[start])

        visited = set()

        def visit(component: str) -> None:
            if component in visited:
                return
            visited.add(component)
            if component in self._cache:
                visited.update(self._cache[component])
                return
            for dependency in self.graph.dependencies(component):
                visit(dependency)

        visit(start)
        visited.remove(start)
        self._cache[start] = frozenset(visited)
        return visited

    def critical_path(self) -> tuple[list[str], float] | None:
        order = self.graph.get_topological_order()
        if order is None:
            return None
        if not order:
            return [], 0

        distance = {}
        successor = {}
        for name in order:
            dependencies = self.graph.dependencies(name)
            if not dependencies:
                distance[name] = 0
                continue
            best = max(dependencies, key=lambda dep: dependencies[dep] + distance[dep])
            distance[name] = dependencies[best] + distance[best]
            successor[name] = best

        start = max(reversed(order), key=distance.get)
        path = [start]
        while path[-1] in successor:
            path.append(successor[path[-1]])
        return path, distance[start]
