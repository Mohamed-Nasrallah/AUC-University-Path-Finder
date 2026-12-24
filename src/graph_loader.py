import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_demo():
    data = json.loads((ROOT / 'data' / 'demo_graph.json').read_text(encoding='utf-8'))
    graph = {node['id']: {} for node in data['nodes']}
    for edge in data['edges']:
        a, b, weight = edge['a'], edge['b'], float(edge['weight'])
        if a not in graph or b not in graph or weight < 0:
            raise ValueError('Invalid demo graph edge')
        graph[a][b] = weight
        graph[b][a] = weight
    return data, graph
