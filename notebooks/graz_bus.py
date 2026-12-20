"""Load the bus lines of the City of Graz (ArcGIS FeatureServer) as GeoDataFrame."""
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests
from shapely.geometry import MultiLineString

LAYER_URL = (
    "https://geodaten.graz.at/mapping/rest/services/"
    "1_3_Verkehrswesen/Oeffentlicher_Verkehr/FeatureServer/0"
)


def download_lines(layer_url=LAYER_URL, page_size=1000):
    """Download all line features of an ArcGIS layer (EPSG:4326)."""
    rows, geoms, offset = [], [], 0
    while True:
        params = {
            "where": "1=1",            # all features
            "outFields": "*",          # all attributes
            "returnGeometry": "true",
            "outSR": 4326,             # return lon/lat
            "f": "json",
            "resultOffset": offset,    # paging: the service limits records per request
            "resultRecordCount": page_size,
        }
        r = requests.get(f"{layer_url}/query", params=params, timeout=60)
        r.raise_for_status()
        data = r.json()
        if "error" in data:
            raise RuntimeError(data["error"])
        feats = data.get("features", [])
        for f in feats:
            paths = (f.get("geometry") or {}).get("paths")
            if not paths:              # skip features without geometry
                continue
            geoms.append(MultiLineString(paths))
            rows.append(f["attributes"])
        if not data.get("exceededTransferLimit") or not feats:
            break
        offset += len(feats)
    return gpd.GeoDataFrame(pd.DataFrame(rows), geometry=geoms, crs=4326)


def load_bus_lines(cache_dir, refresh=False):
    """Return the bus lines; use a local GeoJSON cache so the demo also works offline."""
    cache = Path(cache_dir) / "graz_bus_lines.geojson"
    if cache.exists() and not refresh:
        return gpd.read_file(cache)
    gdf = download_lines()
    cache.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_file(cache, driver="GeoJSON")
    return gdf


def add_length_km(gdf):
    """Add the line length in km. Lengths need a metric CRS: EPSG:31256 (MGI / Austria GK East)."""
    return gdf.assign(length_km=(gdf.to_crs(31256).length / 1000).round(2))
