# Start here — AUC University Path Finder v4

## Windows (recommended)

1. Extract `AUC_University_Path_Finder_v4_Updated.zip` into a new folder.
2. Inside that folder, double-click `RUN_PROJECT.bat`.
3. First run: allow creation of `.venv` and pip installation (internet required).
4. Open `http://localhost:8501` if the browser does not open automatically.
5. Stop with `Ctrl+C` in the terminal.

`app.py` and `requirements.txt` are directly in the extracted folder, **not in a second nested folder**.

## PowerShell alternative

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## What to expect

- The main tab lets you load the authentic AUC campus PDF from AUC's server.
- With the included sample graph, synthetic A* routes appear in a **separately labeled simulation** section.
- Routes are not plotted on the real map until a reviewed pedestrian graph has been imported.
- The second tab shows expanded nodes and the A* vs Dijkstra comparison.
- The third tab documents evidence and allows audited graph import.

See `README.md` for provenance, limitations, and the data verification workflow.
