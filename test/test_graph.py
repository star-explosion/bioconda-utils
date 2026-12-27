"""Tests for filtering recipe dependency graphs."""

import networkx as nx

from bioconda_utils.graph import filter_recipe_dag
from bioconda_utils.recipe import Recipe


def test_filter_recipe_dag_shared_dependencies(tmp_path):
    base, shared, first, second, other = [
        Recipe(tmp_path / name, tmp_path)
        for name in ("base", "shared", "tool-a", "tool-b", "tool-c")
    ]
    dag = nx.DiGraph()
    dag.add_edges_from([(base, shared), (shared, first), (shared, second)])
    dag.add_node(other)

    # Exclusions apply to the initial selection, not its required dependencies.
    result = filter_recipe_dag(dag, ["tool-*", "shared"], ["tool-c", "shared"])
    assert set(result) == {base, shared, first, second}
    assert set(result.edges) == set(dag.edges)


def test_filter_recipe_dag_cycle(tmp_path):
    a = Recipe(tmp_path / "a", tmp_path)
    b = Recipe(tmp_path / "b", tmp_path)
    dag = nx.DiGraph([(a, b), (b, a)])

    assert set(filter_recipe_dag(dag, ["a"], [])) == {a, b}
    assert not filter_recipe_dag(dag, [], [])
