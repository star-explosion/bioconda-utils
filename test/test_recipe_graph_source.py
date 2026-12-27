"""Scheduling recipes after their dependencies finish."""

import asyncio

import networkx as nx

from bioconda_utils._types import Config
from bioconda_utils.autobump import RecipeGraphSource
from bioconda_utils.recipe import Recipe


def test_queue_items_out_of_order(tmp_path, monkeypatch):
    a, b, c, d, e = [Recipe(tmp_path / name, tmp_path) for name in "abcde"]
    dag = nx.DiGraph()
    dag.add_nodes_from([a, b, c, d, e])
    # Finishing b releases c and d in node order. The shared child e
    # must still wait for a, even though it is b's first successor.
    dag.add_edges_from([(b, e), (b, d), (b, c), (a, e)])
    monkeypatch.setattr(RecipeGraphSource, "load_graph", lambda self: dag)
    source = RecipeGraphSource(tmp_path, ["*"], [], False, Config())

    nodes = list(source.dag)
    edges = set(source.dag.edges)

    async def check():
        jobs = asyncio.Queue()
        done = asyncio.Queue()
        producer = asyncio.create_task(source.queue_items(jobs, done))
        assert await jobs.get() is a
        assert await jobs.get() is b
        await done.put(b)
        assert await jobs.get() is c
        assert await jobs.get() is d
        assert jobs.empty()
        await done.put(a)
        assert await jobs.get() is e
        for recipe in (d, e, c):
            await done.put(recipe)
        await producer
        await done.join()
        assert jobs.empty()

    asyncio.run(asyncio.wait_for(check(), timeout=5))
    assert list(source.dag) == nodes
    assert set(source.dag.edges) == edges
