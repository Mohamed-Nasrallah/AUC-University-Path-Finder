# AUC University Path Finder — v4

An academic **A\* Search** teaching project referencing the **American University in Cairo (AUC), New Cairo Campus**.

## What is implemented

- A redesigned, high-contrast Streamlit UI with **Campus map & route**, **A* search explained**, and **Sources & verification** tabs.
- Route planner and route KPIs visible above the map, not hidden in a separate simulation page.
- Official AUC map PDF fetched from the university *on user request* (or uploaded by the user); not repackaged or bundled.
- Ten AUC destination names with links to original evidence.
- Handwritten A* with an expansion trace of `g(n)`, `h(n)` and `f(n)`.
- Dijkstra reference comparison, blocked-edge simulation, and no-route handling.
- Strict JSON import/validation and **route-on-map overlay** for an independently reviewed, georeferenced pedestrian graph.
- Eleven unit tests and a Windows double-click launcher.

## Critical accuracy limitation

**The included connections/costs are synthetic.** They do not describe walkways or real walking distances at AUC. In the default demo mode, the official AUC map and the simulation graph are displayed as separate, clearly labeled visuals. **There is no live shortest pedestrian route drawn across the official map** until an independently verified pedestrian graph has been supplied. The example schema is **not verified and cannot activate real mode as-is**.

The historic campus illustration assigns PDF markers to nine of the ten selected destinations. It does not establish accessible entrances, a pedestrian graph, or meter distances. This app does not certify imported third-party data.

## Run on Windows

Extract ZIP to a folder, then **double-click `RUN_PROJECT.bat`**. It will create a `.venv` and install dependencies the first time. Internet required for install and to fetch the official map.

Or use PowerShell **inside the extracted folder containing `app.py` and `requirements.txt`**:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Visit http://localhost:8501. Stop the server with Ctrl+C.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Real pedestrian dataset workflow (not yet completed)

1. Obtain a current licensed/usable pedestrian walkway survey or map showing traversable links, junctions, and entrances.
2. Record each entrance or junction's location on the **same exact edition** of the PDF first page as normalized `[x,y]` fractions, including source for each node.
3. Record walkable connections with a documented distance in meters and measurement method, and direction if a link is one-way.
4. Have the dataset independently reviewed and only then set `mode=VERIFIED_PEDESTRIAN` and `reviewed=true`.
5. Import a completed JSON using **Sources & verification > Load reviewed graph JSON** and activate it. The app then draws its routes on the PDF based on the imported node coordinates.
6. Confirm alignment to the PDF, route legality, construction changes, and distance calibration on site. Do not label estimates as surveyed.

`data/verified_graph_schema.example.json` is strictly illustrative. No real edges are bundled.

For the bundled unscaled demo topology, heuristic `h=0` ensures admissibility (Dijkstra-equivalent A*). When a calibrated physical coordinate graph becomes available, an admissible straight-line distance heuristic can be implemented and tested to show A*'s performance benefit.

## Sources

- [AUC official maps](https://www.aucegypt.edu/maps)
- [AUC historical illustrated campus PDF](https://dir.aucegypt.edu/files/NCmap.pdf)
- [AUC buildings and spaces](https://www.aucegypt.edu/about/new-cairo-campus/buildings)

This is an **unofficial student project**, not affiliated with AUC.
