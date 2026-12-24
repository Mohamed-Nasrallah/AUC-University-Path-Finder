"""Strict loader for individually audited pedestrian edges and map-image positions.

The supplied repository intentionally includes no verified pedestrian paths.
A reviewer must provide an audited JSON dataset to enable real routing.
"""
import json
import math


def validate_verified(content):
    if isinstance(content, (str, bytes)):
        content = json.loads(content)
    if content.get('mode') != 'VERIFIED_PEDESTRIAN' or content.get('reviewed') is not True:
        raise ValueError('Dataset must explicitly be reviewed and VERIFIED_PEDESTRIAN.')
    nodes = content.get('nodes', [])
    edges = content.get('edges', [])
    if not nodes or not edges:
        raise ValueError('Verified nodes and edges are required.')
    graph = {}
    positions = {}
    names = {}
    for node in nodes:
        node_id = node['id']
        pos = node.get('map_xy')
        if node_id in graph or not isinstance(pos, list) or len(pos) != 2 or not all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in pos):
            raise ValueError('Each node needs a unique ID and normalized map_xy [x,y].')
        if not node.get('source'):
            raise ValueError('Every verified node needs a source.')
        graph[node_id] = {}
        positions[node_id] = pos
        names[node_id] = node.get('name', node_id)
    for edge in edges:
        a, b = edge['a'], edge['b']
        w = edge.get('meters')
        if a not in graph or b not in graph or a == b or not isinstance(w, (int, float)) or not math.isfinite(w) or w <= 0:
            raise ValueError('Edges require valid distinct nodes and positive meter weights.')
        if not edge.get('source') or not edge.get('method'):
            raise ValueError('Each edge must document source and measurement method.')
        graph[a][b] = float(w)
        if edge.get('bidirectional', True):
            graph[b][a] = float(w)
    return graph, positions, names, edges
