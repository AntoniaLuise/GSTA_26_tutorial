import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo

    # make graz_bus.py (same folder) importable
    sys.path.insert(0, str(Path(__file__).parent))
    from graz_bus import add_length_km, load_bus_lines

    # 1) MapLibre for Python (the "pure" bindings)
    from maplibre import Layer, LayerType, MapOptions
    from maplibre.ipywidget import MapWidget
    from maplibre.sources import GeoJSONSource

    # 2) The same renderer through leafmap
    import leafmap.maplibregl as leafmap

    DATA_DIR = Path(__file__).parent.parent / "data"
    return (
        DATA_DIR,
        GeoJSONSource,
        Layer,
        LayerType,
        MapOptions,
        MapWidget,
        add_length_km,
        leafmap,
        load_bus_lines,
        mo,
    )


@app.cell
def _(mo):
    mo.md("""
    # MapLibre in Python, and how leafmap wraps it

    **Planning question:** How is the bus network of Graz structured,
    and which lines are the longest?

    MapLibre GL JS draws maps in the browser with WebGL. You describe
    *data* (a source) and *how to draw it* (a layer with `paint`).
    """)
    return


@app.cell
def _(mo):
    mo.md(
        """
        ## Warm-up: the basemap is just a style

        A MapLibre basemap is a *style* (a JSON document). Pick one and watch
        the same map change. No data layer yet.
        """
    )
    basemap = mo.ui.dropdown(
        options={
            "Liberty (OpenFreeMap)": "liberty",
            "Bright (OpenFreeMap)": "bright",
            "Positron (light, minimal)": "positron",
            "Dark Matter (CARTO)": "dark-matter",
            "Voyager (CARTO)": "voyager",
        },
        value="Liberty (OpenFreeMap)",
        label="Basemap style",
    )
    basemap
    return (basemap,)


@app.cell
def _(basemap, leafmap):
    basemap_demo = leafmap.Map(
        center=[15.44, 47.07], zoom=12, style=basemap.value, height="450px"
    )
    basemap_demo
    return


@app.cell
def _(DATA_DIR, add_length_km, load_bus_lines, mo):
    # First run downloads the data and caches it in data/ (set refresh=True to update)
    lines = load_bus_lines(DATA_DIR)
    lines_km = add_length_km(lines)
    # keep only what we need: smaller and safe to convert to JSON
    slim = lines_km[["length_km", "geometry"]]
    total_km = round(slim["length_km"].sum(), 1)
    mo.md(
        f"**{len(slim)} features**, total length **{total_km} km**. "
        f"Original columns: `{list(lines.columns)}`"
    )
    return lines_km, slim


@app.cell
def _(mo):
    mo.md("""
    ## Part 1: MapLibre for Python

    Three building blocks: **map options**, a **source** and a **layer**.
    Note: MapLibre uses `(longitude, latitude)`.
    """)
    return


@app.cell
def _(GeoJSONSource, Layer, LayerType, MapOptions, MapWidget, slim):
    MapWidget._use_message_queue = False  # layers survive re-rendering in marimo

    _m = MapWidget(
        MapOptions(
            style="https://tiles.openfreemap.org/styles/liberty",
            center=(15.44, 47.07),
            zoom=11,
        ),
        height="500px",
    )
    _m.add_layer(
        Layer(
            id="bus-lines",
            type=LayerType.LINE,
            source=GeoJSONSource(data=slim.__geo_interface__),
            paint={"line-color": "#1f77b4", "line-width": 2},
        )
    )
    _m
    return


@app.cell
def _(mo):
    mo.md("""
    ## Part 2: The same map with leafmap

    `leafmap.maplibregl` builds on the MapLibre Python package.
    `add_gdf` does source + layer in one call, directly from GeoPandas.
    """)
    return


@app.cell
def _(leafmap, slim):
    leafmap_map = leafmap.Map(
        center=[15.44, 47.07], zoom=11, style="liberty", height="500px"
    )
    leafmap_map.add_gdf(
        slim,
        layer_type="line",
        name="Bus lines Graz",
        fit_bounds=False,
        paint={"line-color": "#1f77b4", "line-width": 2},
    )
    leafmap_map
    return


@app.cell
def _(mo):
    mo.md("""
    ## Part 3: Data-driven styling + marimo

    The style reacts to a data column. The slider is a marimo UI element,
    so moving it re-runs the cells below.
    """)
    return


@app.cell
def _(mo):
    percentile = mo.ui.slider(
        start=50, stop=99, value=90, step=1,
        label="Highlight the longest lines (percentile)",
    )
    percentile
    return (percentile,)


@app.cell
def _(mo, percentile, slim):
    threshold = slim["length_km"].quantile(percentile.value / 100)
    view = slim.assign(is_long=slim["length_km"] >= threshold)
    mo.md(
        f"Highlighted: lines of at least **{threshold:.1f} km** "
        f"({int(view['is_long'].sum())} features)."
    )
    return (view,)


@app.cell
def _(leafmap, view):
    data_map = leafmap.Map(
        center=[15.44, 47.07], zoom=11, pitch=0, bearing=0,
        style="liberty", height="650px",
    )
    data_map.add_gdf(
        view,
        layer_type="line",
        name="Bus lines Graz",
        fit_bounds=False,
        paint={
            # MapLibre expressions: choose colour and width from a data property
            "line-color": ["case", ["get", "is_long"], "#d62728", "#1f77b4"],
            "line-width": ["case", ["get", "is_long"], 4, 1.5],
        },
    )
    data_map
    return


@app.cell
def _(lines_km, mo):
    top10 = (
        lines_km.drop(columns="geometry")
        .sort_values("length_km", ascending=False)
        .head(10)
    )
    mo.ui.table(top10, selection=None)
    return


@app.cell
def _(mo):
    mo.md("""
    ## Pure MapLibre vs. leafmap

    | | MapLibre for Python | leafmap.maplibregl |
    |---|---|---|
    | Data | GeoJSON dict | GeoDataFrame, file, URL |
    | Code | source + layer objects | `add_gdf(..., paint=...)` |
    | Control | full style spec | convenient shortcuts |
    """)
    return


@app.cell
def _(view):
    # Fallback if a MapLibre widget does not render: folium map via GeoPandas
    view.explore(column="length_km", cmap="viridis", tiles="CartoDB positron")
    return


if __name__ == "__main__":
    app.run()
