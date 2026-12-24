# Changes from v3

1. Reorganized UI around an integrated route planner, route metrics and official map tab.
2. Official map stays visually distinct from synthetic demo route graph. No false map route overlays.
3. Added a trace of each A* expanded node with g, h, f values.
4. Added side-by-side A* vs Dijkstra explored-node metrics and cost consistency feedback.
5. Added a constrained reviewed-dataset import, plus overlay of reviewed route points onto the official PDF (when data is actually supplied).
6. Kept widget-reset logic in callbacks to avoid StreamlitWidgetAlreadyInstantiatedError.
7. Added one-click Windows startup launcher and bundled ZIP with project files at ZIP root (avoids nested-folder issues).
8. Added tests for audited graph validation and A* trace; 11 unit tests passed in development environment.

**Not implemented:** A verified AUC pedestrian graph or reliable meter distances; source maps do not provide enough evidence. These must not be invented.
