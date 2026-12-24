# AUC University Path Finder

## Project Overview
Build a working, interactive campus navigation application for **The American University in Cairo (AUC), New Cairo Campus**. The app finds the shortest available pedestrian route between two selected destinations using an **A* Search algorithm implemented from scratch**.

This is an educational AI search project. Do **not** invent or present unverified campus paths, coordinates, or distances as official facts.

## Initial Scope: 10 Destinations
Use these as the initial candidate destinations; confirm their current names, locations, and accessibility against official AUC campus resources before finalizing the graph:

1. AUC Library
2. School of Sciences and Engineering
3. Campus Center
4. Administration Building
5. Mostafa Core Academic Center
6. Bartlett Plaza
7. University Garden
8. AUC Center for the Arts
9. AUC Portal
10. Americana Food Court

Some destinations may be plazas, facilities, or areas rather than individual buildings. Associate each destination with an appropriate accessible pedestrian entrance/point on the graph.

## Reference Sources
- Official campus maps: https://www.aucegypt.edu/maps
- Campus map PDF (verify accessibility and currency): https://dir.aucegypt.edu/files/NCmap.pdf

Do not automatically scrape or redistribute copyrighted maps. If a usable map image is not supplied or licensing is unclear, create an **original schematic map** with a clear label: "Illustrative campus schematic — not an official navigation map." Support replacing it later with a properly licensed campus map.

## Critical Data Integrity Rules
- Do not invent real-world walkway connections, building positions, or meter distances.
- Keep confirmed and illustrative data separate (e.g., `data/auc_verified.json` and `data/demo_graph.json`).
- If actual campus path data is unavailable, ship a fully functional **Demo Mode** using explicitly synthetic coordinates, distances, and edges. Label all demo routes and costs as illustrative; never call them real AUC walking distances.
- Only enable **Verified Campus Mode** when there is enough reviewed data for a connected pedestrian graph.
- Document the source and verification status for every real-world node/edge.
- An unreachable destination must show "No available route," not a fabricated route.

## Graph Model
Use a **weighted pedestrian graph**:
- Nodes: destination access points plus additional walkway intersections and turning points.
- Edges: walkable pedestrian connections only; optionally bidirectional where appropriate.
- Weights: measured or validated walking distance in meters. For demo data, use explicitly illustrative weights.
- Coordinates: use a consistent coordinate system for rendering and the heuristic.
- Closed paths: disable selected edges and rerun A* without modifying the source graph.

## A* Algorithm (implement manually)
Use a priority queue (`heapq`), `g_score`, `f_score`, `came_from`, and a closed/expanded set. Define:

`f(n) = g(n) + h(n)`

- `g(n)`: known shortest cost from start to n.
- `h(n)`: admissible estimated remaining cost to goal.
- `f(n)`: estimated total cost through n.

For a verified distance-based graph with georeferenced coordinates, use straight-line distance in meters as the heuristic, provided edge distances are at least the corresponding straight-line distances. For schematic/demo coordinates without a defensible physical scale, use `h(n) = 0` (Dijkstra-equivalent A*) or a mathematically justified admissible heuristic. Never mix pixel distances and meter costs without conversion. Support stale heap entries and reconstruct the path correctly. Define "explored nodes" consistently as nodes expanded (removed from the priority queue for processing).

## User Interface
Build with **Python + Streamlit**. Provide:
- Start location dropdown
- Destination dropdown
- Find Route button
- Campus graph/map visualization with highlighted route
- Selectable blocked edges (and Restore All Paths)
- Total path cost, explored node count, and ordered route stops
- Clear status indicating Demo Mode vs Verified Campus Mode
- Helpful messages for same start/destination and unreachable destinations
- Optional display of expanded nodes for AI explanation

Use `networkx` only for graph data handling or optional independent verification; do not call its built-in A* to implement the primary solver. Use `matplotlib` or `plotly` for the route visualization.

## Suggested Repository Layout
```text
auc-university-path-finder/
├── README.md
├── requirements.txt
├── app.py
├── algorithms/
│   ├── __init__.py
│   └── astar.py
├── data/
│   ├── demo_graph.json
│   └── auc_verified.json
├── src/
│   ├── __init__.py
│   ├── graph_loader.py
│   └── visualization.py
├── tests/
│   └── test_astar.py
└── assets/
    └── README.md
```

## Implementation Phases
1. Scaffold project and dependencies.
2. Build a clearly labeled demo graph with the 10 candidate destination labels and additional intersection nodes; validate connectivity.
3. Implement and unit-test A* from scratch.
4. Build Streamlit interface and route visualization.
5. Implement edge blocking and no-route handling.
6. Add a documented import/validation process for verified AUC campus data and a replaceable map asset.
7. Polish documentation, screenshots, and demonstration scenarios.

## Acceptance Tests
- Shortest path matches a known reference graph.
- A* route cost matches Dijkstra's cost on nonnegative weighted test graphs.
- Blocked edge forces a detour or returns no route.
- Start equals destination returns cost 0 and a one-node route.
- Disconnected graph returns no route.
- Explored node count is deterministic for fixed graph, tie-breaking, and heuristic.
- UI never labels demo costs as real distances.
- Tests can run with `pytest`.

## Deliverables
A runnable Streamlit app, hand-written A* implementation, demo graph and schema for verified AUC data, unit tests, requirements, and setup instructions.

## Run Instructions
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
streamlit run app.py
```

## Instructions for Codex
Implement the project end to end using this specification. Start with a functional and clearly labeled illustrative demo; do not wait for real map data to write the application. Never silently substitute fabricated campus facts for verified data. Keep the A* logic readable and documented for an academic project defense. Report what was implemented, what was tested, and what real campus information remains to be verified.
