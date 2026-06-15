# interpolation_map.py
# Creates three demonstration interpolation maps for DFW environmental risk
# using data collected by batch_collect_dfw.py.
#
# Maps produced:
#   maps/dfw_interp_heat_index.html        — heat index surface
#   maps/dfw_interp_aqi.html               — AQI surface
#   maps/dfw_interp_compound_risk.html     — Environmental Compound Risk surface
#
# IMPORTANT: All outputs are demonstration surfaces created by linear spatial
# interpolation from a set of sampled DFW locations. They are not official
# EPA or NWS regulatory data and should not be used for health decisions.
#
# Run from the project root:
#   python src/interpolation_map.py
# (Run src/batch_collect_dfw.py first to generate the input data.)

import os
import csv
import sys
import io
import base64

import numpy as np
import matplotlib
matplotlib.use("Agg")  # non-interactive backend — must be before pyplot import
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from scipy.interpolate import griddata
from PIL import Image
import folium
import folium.raster_layers

# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------

MAPS_DIR  = os.path.join(os.path.dirname(__file__), "..", "maps")
BATCH_CSV = os.path.join(os.path.dirname(__file__), "..", "outputs", "dfw_batch_environmental_risk.csv")

# DFW bounding box — matches the geocoder validation bounds
LAT_MIN, LAT_MAX = 32.20, 33.80
LON_MIN, LON_MAX = -98.10, -96.20

GRID_SIZE = 300  # pixels per dimension for the interpolated surface

DISCLAIMER = (
    "DEMONSTRATION MAP — Interpolated surface from sampled DFW locations. "
    "Not official EPA or NWS regulatory data."
)

# Compound risk: discrete 5-color scale matching the marker legend in map_maker.py
_COMPOUND_COLORS = ["#72b026", "#f69730", "#d63e2a", "#d252b9", "#38aadd"]
_COMPOUND_CMAP   = mcolors.ListedColormap(_COMPOUND_COLORS)
_COMPOUND_NORM   = mcolors.BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5, 4.5], 5)

# AQI: EPA standard color ramp (green → yellow → orange → red → purple)
_AQI_COLORS = ["#00e400", "#ffff00", "#ff7e00", "#ff0000", "#8f3f97"]
_AQI_CMAP   = mcolors.LinearSegmentedColormap.from_list("AQI", _AQI_COLORS)


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def _read_batch_csv():
    """Read the batch output CSV. Raises FileNotFoundError if missing."""
    if not os.path.isfile(BATCH_CSV):
        raise FileNotFoundError(
            f"Batch data not found: {BATCH_CSV}\n"
            "Run  python src/batch_collect_dfw.py  first."
        )
    rows = []
    with open(BATCH_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                row["_lat"] = float(row["latitude"])
                row["_lon"] = float(row["longitude"])
                rows.append(row)
            except (ValueError, KeyError):
                continue
    return rows


# ---------------------------------------------------------------------------
# Interpolation
# ---------------------------------------------------------------------------

def _build_grid(rows, value_key, cast=float):
    """
    Interpolate a single variable over the DFW bounding box grid.

    Uses linear interpolation inside the convex hull of sample points
    and nearest-neighbor fill for the edges outside the hull.

    Returns:
        grid (ndarray): shape (GRID_SIZE, GRID_SIZE), north-to-south rows,
                        west-to-east columns.
        lats, lons, values: raw sample arrays for plotting markers.
    """
    lats   = np.array([r["_lat"] for r in rows])
    lons   = np.array([r["_lon"] for r in rows])
    values = np.array([cast(r[value_key]) for r in rows])

    # Grid: row 0 = north (LAT_MAX), last row = south (LAT_MIN)
    lat_lin = np.linspace(LAT_MAX, LAT_MIN, GRID_SIZE)
    lon_lin = np.linspace(LON_MIN, LON_MAX, GRID_SIZE)
    lon_grid, lat_grid = np.meshgrid(lon_lin, lat_lin)

    points = np.column_stack([lats, lons])

    grid = griddata(points, values, (lat_grid, lon_grid), method="linear")
    grid_near = griddata(points, values, (lat_grid, lon_grid), method="nearest")

    nan_mask = np.isnan(grid)
    grid[nan_mask] = grid_near[nan_mask]

    return grid, lats, lons, values


# ---------------------------------------------------------------------------
# Image encoding
# ---------------------------------------------------------------------------

def _grid_to_data_uri(grid, cmap, norm):
    """
    Convert a 2-D grid to a self-contained PNG data URI using the given
    colormap and norm.  The URI is passed directly to folium.ImageOverlay.
    """
    rgba_float = cmap(norm(grid))                   # shape (H, W, 4), values 0-1
    rgba_uint8 = (rgba_float * 255).astype(np.uint8)

    img = Image.fromarray(rgba_uint8, "RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode("utf-8")
    return f"data:image/png;base64,{b64}"


# ---------------------------------------------------------------------------
# Shared HTML helpers
# ---------------------------------------------------------------------------

def _disclaimer_element():
    html = f"""
    <div style="
        position: fixed; bottom: 30px; right: 30px; z-index: 9999;
        background: rgba(255,255,255,0.93); padding: 8px 12px;
        border: 1px solid #bbb; border-radius: 5px;
        font-family: Arial, sans-serif; font-size: 11px; max-width: 270px;
        color: #444; line-height: 1.45;
        box-shadow: 1px 1px 4px rgba(0,0,0,0.15);
    "><b>Note:</b> {DISCLAIMER}</div>
    """
    return folium.Element(html)


def _circle_markers(m, rows, tooltip_fn):
    """Add white circle markers for each sample location."""
    for r in rows:
        folium.CircleMarker(
            location=[r["_lat"], r["_lon"]],
            radius=4,
            color="black",
            weight=1,
            fill=True,
            fill_color="white",
            fill_opacity=0.85,
            tooltip=tooltip_fn(r),
        ).add_to(m)


def _base_map():
    m = folium.Map(tiles="OpenStreetMap")
    m.fit_bounds([[LAT_MIN, LON_MIN], [LAT_MAX, LON_MAX]])
    return m


def _overlay(m, data_uri):
    folium.raster_layers.ImageOverlay(
        image=data_uri,
        bounds=[[LAT_MIN, LON_MIN], [LAT_MAX, LON_MAX]],
        opacity=0.55,
    ).add_to(m)


# ---------------------------------------------------------------------------
# Map 1 — Heat index
# ---------------------------------------------------------------------------

def create_heat_index_map(rows):
    print("[Interp] Building heat index interpolation map...")

    grid, lats, lons, values = _build_grid(rows, "heat_index_f")

    vmin = max(60.0,  float(np.nanmin(values)) - 2)
    vmax = min(135.0, float(np.nanmax(values)) + 2)

    cmap = plt.get_cmap("RdYlGn_r")
    norm = mcolors.Normalize(vmin=vmin, vmax=vmax)

    data_uri = _grid_to_data_uri(grid, cmap, norm)

    m = _base_map()
    _overlay(m, data_uri)
    _circle_markers(
        m, rows,
        lambda r: f"{r['location_name']}: {r['heat_index_f']}°F ({r['heat_risk']})",
    )

    legend_html = f"""
    <div style="
        position: fixed; bottom: 30px; left: 30px; z-index: 9999;
        background: white; padding: 10px 16px 12px 14px;
        border: 1px solid #bbb; border-radius: 6px;
        font-family: Arial, sans-serif; font-size: 13px; line-height: 1.7;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.2);
    ">
        <b>Heat Index (°F)</b><br>
        <span style="
            background: linear-gradient(to right, #006837, #ffffbf, #a50026);
            display: inline-block; width: 140px; height: 13px;
            border: 1px solid #aaa; vertical-align: middle;
        "></span><br>
        <span style="font-size:11px;">{vmin:.0f}°F (cooler)</span>
        <span style="float:right; font-size:11px;">{vmax:.0f}°F (hotter)</span><br>
        <span style="font-size:11px; color:#555;">&#9675; Sample locations</span>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    m.get_root().html.add_child(_disclaimer_element())

    os.makedirs(MAPS_DIR, exist_ok=True)
    filepath = os.path.join(MAPS_DIR, "dfw_interp_heat_index.html")
    m.save(filepath)
    print(f"[Interp] Saved: {filepath}")
    return filepath


# ---------------------------------------------------------------------------
# Map 2 — AQI
# ---------------------------------------------------------------------------

def create_aqi_map(rows):
    print("[Interp] Building AQI interpolation map...")

    grid, lats, lons, values = _build_grid(rows, "aqi_value")

    vmin, vmax = 0, 200

    norm     = mcolors.Normalize(vmin=vmin, vmax=vmax)
    data_uri = _grid_to_data_uri(grid, _AQI_CMAP, norm)

    m = _base_map()
    _overlay(m, data_uri)
    _circle_markers(
        m, rows,
        lambda r: f"{r['location_name']}: AQI {r['aqi_value']} ({r['aqi_category']})",
    )

    legend_html = """
    <div style="
        position: fixed; bottom: 30px; left: 30px; z-index: 9999;
        background: white; padding: 10px 16px 12px 14px;
        border: 1px solid #bbb; border-radius: 6px;
        font-family: Arial, sans-serif; font-size: 13px; line-height: 1.7;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.2);
    ">
        <b>AQI Value</b><br>
        <span style="
            background: linear-gradient(to right, #00e400, #ffff00, #ff7e00, #ff0000, #8f3f97);
            display: inline-block; width: 140px; height: 13px;
            border: 1px solid #aaa; vertical-align: middle;
        "></span><br>
        <span style="font-size:11px;">0 — Good</span>
        <span style="float:right; font-size:11px;">200 — Unhealthy</span><br>
        <span style="font-size:11px; color:#555;">&#9675; Sample locations</span>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    m.get_root().html.add_child(_disclaimer_element())

    os.makedirs(MAPS_DIR, exist_ok=True)
    filepath = os.path.join(MAPS_DIR, "dfw_interp_aqi.html")
    m.save(filepath)
    print(f"[Interp] Saved: {filepath}")
    return filepath


# ---------------------------------------------------------------------------
# Map 3 — Environmental Compound Risk
# ---------------------------------------------------------------------------

def create_compound_risk_map(rows):
    print("[Interp] Building Environmental Compound Risk interpolation map...")

    grid, lats, lons, values = _build_grid(rows, "env_compound_index", cast=int)
    grid = np.clip(grid, 0, 4)

    data_uri = _grid_to_data_uri(grid, _COMPOUND_CMAP, _COMPOUND_NORM)

    m = _base_map()
    _overlay(m, data_uri)
    _circle_markers(
        m, rows,
        lambda r: f"{r['location_name']}: {r['environmental_compound_risk']}",
    )

    legend_html = """
    <div style="
        position: fixed; bottom: 30px; left: 30px; z-index: 9999;
        background: white; padding: 10px 16px 12px 14px;
        border: 1px solid #bbb; border-radius: 6px;
        font-family: Arial, sans-serif; font-size: 13px; line-height: 1.8;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.2);
    ">
        <b>Environmental Compound Risk</b><br>
        <span style="background:#72b026; display:inline-block; width:16px; height:12px; border:1px solid #999; vertical-align:middle;"></span> Low<br>
        <span style="background:#f69730; display:inline-block; width:16px; height:12px; border:1px solid #999; vertical-align:middle;"></span> Moderate<br>
        <span style="background:#d63e2a; display:inline-block; width:16px; height:12px; border:1px solid #999; vertical-align:middle;"></span> High<br>
        <span style="background:#d252b9; display:inline-block; width:16px; height:12px; border:1px solid #999; vertical-align:middle;"></span> Very High<br>
        <span style="background:#38aadd; display:inline-block; width:16px; height:12px; border:1px solid #999; vertical-align:middle;"></span> Extreme<br>
        <span style="font-size:11px; color:#555;">&#9675; Sample locations</span>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    m.get_root().html.add_child(_disclaimer_element())

    os.makedirs(MAPS_DIR, exist_ok=True)
    filepath = os.path.join(MAPS_DIR, "dfw_interp_compound_risk.html")
    m.save(filepath)
    print(f"[Interp] Saved: {filepath}")
    return filepath


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def create_all_interpolation_maps():
    """
    Read the batch CSV and produce all three interpolation maps.
    Run src/batch_collect_dfw.py first to generate the input data.
    """
    try:
        rows = _read_batch_csv()
    except FileNotFoundError as e:
        print(f"[Interp] {e}")
        return None

    print(f"[Interp] {len(rows)} locations loaded.\n")

    paths = [
        create_heat_index_map(rows),
        create_aqi_map(rows),
        create_compound_risk_map(rows),
    ]

    print(f"\n[Interp] All three maps saved to: {os.path.abspath(MAPS_DIR)}")
    return paths


if __name__ == "__main__":
    create_all_interpolation_maps()
