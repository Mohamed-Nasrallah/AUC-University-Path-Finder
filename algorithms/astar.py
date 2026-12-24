"""A* implementation from scratch, with a transparent expansion trace.

A* optimality requires an admissible heuristic (and nonnegative weights).
The bundled demo uses h=0 because its costs have no physical scale.
"""
import heapq
import itertools
import math


def search(graph, start, goal, blocked=(), heuristic=None):
    if start not in graph or goal not in graph:
        raise ValueError('Unknown start or destination')
    h = heuristic if heuristic is not None else (lambda _node, _goal: 0.0)
    blocked_set = {frozenset(e) for e in blocked}
    sequence = itertools.count()
    g_score = {start: 0.0}
    came_from = {}
    heap = [(float(h(start, goal)), next(sequence), 0.0, start)]
    expanded_best = {}
    expanded_order = []
    trace = []
    while heap:
        f, _, current_g, current = heapq.heappop(heap)
        if current_g > g_score.get(current, math.inf) + 1e-9:
            continue
        if current_g >= expanded_best.get(current, math.inf) - 1e-9:
            continue
        hv = float(h(current, goal))
        if not math.isfinite(hv) or hv < 0:
            raise ValueError('Heuristic must be finite and nonnegative')
        expanded_best[current] = current_g
        expanded_order.append(current)
        trace.append({'step': len(trace) + 1, 'node': current, 'g': current_g, 'h': hv, 'f': current_g + hv})
        if current == goal:
            path = [goal]
            while path[-1] != start:
                path.append(came_from[path[-1]])
            return {'path': path[::-1], 'cost': current_g, 'explored': len(expanded_order), 'expanded': expanded_order, 'trace': trace}
        for neighbor, weight in graph[current].items():
            if not math.isfinite(weight) or weight < 0:
                raise ValueError('Edge weights must be finite and nonnegative')
            if frozenset((current, neighbor)) in blocked_set:
                continue
            candidate = current_g + weight
            if candidate + 1e-9 < g_score.get(neighbor, math.inf):
                g_score[neighbor] = candidate
                came_from[neighbor] = current
                hn = float(h(neighbor, goal))
                if not math.isfinite(hn) or hn < 0:
                    raise ValueError('Heuristic must be finite and nonnegative')
                heapq.heappush(heap, (candidate + hn, next(sequence), candidate, neighbor))
    return {'path': [], 'cost': None, 'explored': len(expanded_order), 'expanded': expanded_order, 'trace': trace}


def dijkstra(graph, start, goal, blocked=()):
    return search(graph, start, goal, blocked=blocked, heuristic=lambda _node, _goal: 0.0)
