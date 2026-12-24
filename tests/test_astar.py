import pytest
from algorithms.astar import search, dijkstra
from src.graph_loader import load_demo


def test_shortest():
    g = {'A': {'B': 2, 'C': 8}, 'B': {'A': 2, 'C': 1}, 'C': {'A': 8, 'B': 1}}
    result = search(g, 'A', 'C')
    assert result['path'] == ['A', 'B', 'C']
    assert result['cost'] == 3


def test_blocked():
    g = {'A': {'B': 2, 'C': 8}, 'B': {'A': 2, 'C': 1}, 'C': {'A': 8, 'B': 1}}
    assert search(g, 'A', 'C', [('B', 'C')])['cost'] == 8


def test_unreachable():
    g = {'A': {}, 'B': {}}
    assert search(g, 'A', 'B')['cost'] is None


def test_same():
    g = {'A': {}}
    assert search(g, 'A', 'A')['path'] == ['A']
    assert search(g, 'A', 'A')['cost'] == 0


def test_all_demo_pairs():
    _, graph = load_demo()
    for start in graph:
        for goal in graph:
            assert search(graph, start, goal)['cost'] == dijkstra(graph, start, goal)['cost']


def test_negative_weight():
    with pytest.raises(ValueError):
        search({'A': {'B': -1}, 'B': {}}, 'A', 'B')
