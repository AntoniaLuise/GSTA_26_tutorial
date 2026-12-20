# MapLibre in Python and how leafmap wraps it (marimo tutorial)

Short tutorial project (5-minute video). Everything runs in Python with [marimo](https://marimo.io).

**Planning question:** How is the bus network of Graz structured, and which lines are the longest?

## What you will see

1. MapLibre for Python: map options, source, layer, `paint`
2. The same map with `leafmap.maplibregl` (`add_gdf`)
3. Data-driven styling with MapLibre expressions and a marimo slider

## Setup (Windows PowerShell, fresh environment)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m marimo edit notebooks/maplibre_leafmap_tutorial.py
```

macOS/Linux: `source .venv/bin/activate` instead of the activation line.

## Project structure

```
.
├── README.md
├── requirements.txt
├── .gitignore
├── data/                                   # local cache of the downloaded bus lines
└── notebooks/
    ├── maplibre_leafmap_tutorial.py        # marimo notebook
    └── graz_bus.py                         # data loader (ArcGIS service)
```

## Notes

- The first run downloads the bus lines from the City of Graz service and caches them in `data/`. Call `load_bus_lines(DATA_DIR, refresh=True)` to update.
- The base map style comes from OpenFreeMap (`tiles.openfreemap.org`), so an internet connection is needed.
- MapLibre uses `(lon, lat)`; lengths are computed in EPSG:31256, not in degrees.
- The last notebook cell is a folium fallback map in case a MapLibre widget does not render in your marimo version.
- This project has not been run by the author of the template. Test it once before recording.

## Data and credits

Bus lines: Stadt Graz, layer `Buslinien_Graz` of `1_3_Verkehrswesen/Oeffentlicher_Verkehr` on geodaten.graz.at. 

