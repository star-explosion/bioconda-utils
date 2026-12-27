"""Tests for filtering recipe dependency graphs."""

import networkx as nx

from bioconda_utils.graph import filter_recipe_dag
from bioconda_utils.recipe import Recipe


def test_filter_recipe_dag_wildcard(tmp_path):
    dep, tool, other = [
        Recipe(tmp_path / name, tmp_path) for name in ("dep", "tool", "other")
    ]
    dag = nx.DiGraph()
    dag.add_edge(dep, tool)
    dag.add_node(other)

    result = filter_recipe_dag(dag, ["*"], [])
    assert list(result) == list(dag)
    assert list(result.edges) == [(dep, tool)]
    assert nx.is_frozen(result)
    assert not nx.is_frozen(dag)

    # Excluded recipes can still be required by a selected recipe.
    result = filter_recipe_dag(dag, ["*"], ["dep", "other"])
    assert set(result) == {dep, tool}
