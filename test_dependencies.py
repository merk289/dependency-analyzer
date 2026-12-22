import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

from dependency_analyzer import DependencyAnalyzer
from dependency_graph import DependencyGraph
from graph_io import load_graph
from visualization import save_svg


EXAMPLES = Path(__file__).parent / "examples"


class DependencyTests(unittest.TestCase):
    def setUp(self):
        self.graph = load_graph(EXAMPLES / "dependencies.txt")
        self.analyzer = DependencyAnalyzer(self.graph)

    def test_build_order(self):
        self.assertTrue(self.graph.is_acyclic())
        self.assertEqual(self.graph.get_topological_order(), ["D", "B", "E", "C", "A"])

    def test_bfs_levels(self):
        levels = self.analyzer.find_dependencies_bfs("A")
        self.assertEqual(levels, [["B", "C"], ["D", "E"], ["B"]])

    def test_dfs_and_cache(self):
        expected = {"B", "C", "D", "E"}
        result = self.analyzer.find_dependencies_dfs("A")
        self.assertEqual(result, expected)
        result.clear()
        with patch.object(self.graph, "dependencies", side_effect=AssertionError):
            self.assertEqual(self.analyzer.find_dependencies_dfs("A"), expected)
        self.graph.add_dependency("D", "F")
        self.assertEqual(self.analyzer.find_dependencies_dfs("A"), expected | {"F"})

    def test_cycle(self):
        graph = load_graph(EXAMPLES / "cycle.txt")
        analyzer = DependencyAnalyzer(graph)
        self.assertFalse(graph.is_acyclic())
        self.assertIsNone(graph.get_topological_order())
        self.assertIsNone(analyzer.critical_path())
        self.assertEqual(analyzer.find_dependencies_bfs("A"), [["B"], ["C"]])
        self.assertEqual(analyzer.find_dependencies_dfs("A"), {"B", "C"})
        self.assertEqual(analyzer.find_dependencies_dfs("C"), {"A", "B"})

    def test_self_loop_in_separate_component(self):
        self.graph.add_dependency("X", "X")
        self.assertFalse(self.graph.is_acyclic())
        self.assertEqual(self.analyzer.find_dependencies_bfs("X"), [])
        self.assertEqual(self.analyzer.find_dependencies_dfs("X"), set())

    def test_empty_and_isolated(self):
        graph = DependencyGraph()
        analyzer = DependencyAnalyzer(graph)
        self.assertEqual(graph.get_topological_order(), [])
        self.assertEqual(analyzer.critical_path(), ([], 0))
        graph.add_component("X")
        self.assertEqual(graph.get_topological_order(), ["X"])
        self.assertEqual(analyzer.find_dependencies_bfs("X"), [])
        self.assertEqual(analyzer.find_dependencies_dfs("X"), set())

    def test_missing_component(self):
        with self.assertRaises(ValueError):
            self.analyzer.find_dependencies_bfs("X")
        with self.assertRaises(ValueError):
            self.analyzer.find_dependencies_dfs("X")

    def test_weighted_path(self):
        graph = load_graph(EXAMPLES / "weighted.txt")
        analyzer = DependencyAnalyzer(graph)
        self.assertEqual(analyzer.critical_path(), (["A", "C", "E", "B", "D"], 13))
        graph.add_dependency("A", "B", 10)
        self.assertEqual(analyzer.critical_path(), (["A", "B", "D"], 14))
        self.assertEqual(analyzer.find_dependencies_bfs("A")[0], ["B", "C"])

    def test_invalid_weights(self):
        for weight in (-1, float("inf"), float("nan")):
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                self.graph.add_dependency("A", "B", weight)

    def test_file_formats(self):
        with TemporaryDirectory() as directory:
            file = Path(directory) / "input.txt"
            file.write_text("Модуль зависит от B и C\nB: D (1.5)\n\nX", encoding="utf-8-sig")
            graph = load_graph(file)
            self.assertEqual(graph.dependencies("Модуль"), {"B": 1, "C": 1})
            self.assertEqual(graph.dependencies("B"), {"D": 1.5})
            self.assertEqual(graph.dependencies("X"), {})
            file.write_text("A: B\nB: C (x)", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Строка 2"):
                load_graph(file)

    def test_svg(self):
        with TemporaryDirectory() as directory:
            file = Path(directory) / "graph.svg"
            path, _ = self.analyzer.critical_path()
            save_svg(self.graph, path, file)
            root = ElementTree.parse(file).getroot()
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            self.assertTrue(set(self.graph.components).issubset(root.itertext()))


if __name__ == "__main__":
    unittest.main()
