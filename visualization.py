from pathlib import Path

import networkx as nx
from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from dependency_graph import DependencyGraph


def save_svg(graph: DependencyGraph, path: list[str], output: Path) -> None:
    network = nx.DiGraph()
    network.add_nodes_from(graph.components)
    for source in graph.components:
        for target, weight in graph.dependencies(source).items():
            network.add_edge(source, target, weight=weight)

    if nx.is_planar(network):
        positions = nx.planar_layout(network)
    else:
        positions = nx.spring_layout(network, seed=42, weight=None)

    accent = "#c44b20"
    regular = "#62768c"
    critical = set(zip(path, path[1:]))
    colors = [accent if edge in critical else regular for edge in network.edges]
    widths = [2.8 if edge in critical else 1.6 for edge in network.edges]
    labels = {edge: f"{data['weight']:g}" for edge, data in network.edges.items()}
    figure = Figure(figsize=(9, 6), layout="constrained")
    axes = figure.subplots()
    axes.set_axis_off()
    axes.set_title("Граф зависимостей", fontsize=18, color="#18334c", pad=18)
    size = max(1900, (max(map(len, network), default=0) * 9 + 12) ** 2)
    nx.draw_networkx_nodes(network, positions, ax=axes, node_size=size, node_color="#18334c")
    nx.draw_networkx_labels(network, positions, ax=axes, font_color="white", font_weight="bold")
    nx.draw_networkx_edges(
        network, positions, ax=axes, node_size=size, edge_color=colors,
        width=widths, arrowsize=20, min_target_margin=24,
    )
    nx.draw_networkx_edge_labels(
        network, positions, ax=axes, edge_labels=labels, rotate=False,
        font_size=11, font_color="#18334c",
    )
    if critical:
        legend = Line2D([], [], color=accent, linewidth=3, label="Критический путь")
        axes.legend(handles=[legend], loc="upper left", frameon=False)
    axes.margins(0.15)
    with rc_context({"svg.fonttype": "none", "svg.hashsalt": "dependencies"}):
        figure.savefig(output, format="svg", metadata={"Date": None})
