# map_maker.py
# Two mapping functions:
#   create_map()     — single-session map, called by main.py after each run.
#   create_log_map() — multi-location summary map built from the CSV session log.

import os
import csv
import folium

MAPS_DIR = os.path.join(os.path.dirname(__file__), "..", "maps")

_COMPOUND_RISK_COLORS = {
    "Low":       "green",
    "Moderate":  "orange",
    "High":      "red",
    "Very High": "purple",
    "Extreme":   "blue",
}


def _marker_color(session_data):
    """Return a folium-compatible color string based on Environmental Compound Risk."""
    risk = session_data.get("environmental_compound_risk", "")
    return _COMPOUND_RISK_COLORS.get(risk, "blue")


def _safe_filename(location_name):
    """Convert a location name to a safe string for use in a filename."""
    safe = location_name.lower().replace(",", "").replace(" ", "_")
    safe = "".join(c for c in safe if c.isalnum() or c == "_")
    return safe[:30]


def _popup_html(session_data):
    """Build the HTML string shown inside the map marker popup."""
    return f"""
    <div style="font-family: Arial, sans-serif; font-size: 13px; min-width: 220px;">
      <b style="font-size: 14px;">{session_data.get("location_name", "Unknown")}</b>
      <hr style="margin: 4px 0;">

      <b>Air Quality</b><br>
      AQI: {session_data.get("aqi_value", "N/A")} — {session_data.get("aqi_category", "N/A")}<br>
      Pollutant: {session_data.get("dominant_pollutant", "N/A")}<br>
      <br>

      <b>Heat Conditions</b><br>
      Temperature: {session_data.get("temperature_f", "N/A")}°F<br>
      Relative Humidity: {session_data.get("relative_humidity", "N/A")}%<br>
      Heat Index: {session_data.get("heat_index_f", "N/A")}°F<br>
      Heat Risk: {session_data.get("heat_risk", "N/A")}<br>
      <br>

      <b>Risk Assessment</b><br>
      Environmental Compound Risk: {session_data.get("environmental_compound_risk", "N/A")}<br>
      Personalized Caution Level: {session_data.get("personalized_caution", "N/A")}<br>
    </div>
    """.strip()


# ---------------------------------------------------------------------------
# Shared legend — injected into every map as a fixed HTML overlay
# ---------------------------------------------------------------------------

_LEGEND_HTML = """
<div style="
    position: fixed;
    bottom: 30px;
    left: 30px;
    z-index: 9999;
    background-color: white;
    padding: 10px 16px 12px 14px;
    border: 1px solid #bbb;
    border-radius: 6px;
    font-family: Arial, sans-serif;
    font-size: 13px;
    line-height: 1.8;
    box-shadow: 2px 2px 6px rgba(0,0,0,0.2);
">
  <b>Environmental Compound Risk</b><br>
  <span style="color:#72b026; font-size:16px;">&#9679;</span>&nbsp;Low<br>
  <span style="color:#f69730; font-size:16px;">&#9679;</span>&nbsp;Moderate<br>
  <span style="color:#d63e2a; font-size:16px;">&#9679;</span>&nbsp;High<br>
  <span style="color:#d252b9; font-size:16px;">&#9679;</span>&nbsp;Very High<br>
  <span style="color:#38aadd; font-size:16px;">&#9679;</span>&nbsp;Extreme<br>
</div>
"""


def _add_legend(m):
    """Inject the Environmental Compound Risk legend into a folium map."""
    m.get_root().html.add_child(folium.Element(_LEGEND_HTML))


def create_map(session_data):
    """
    Create a folium map for a single session and save it to maps/.

    Parameters:
        session_data (dict): The complete session dictionary from main.py.

    Returns:
        str: Full path to the saved HTML map file.
             Returns None if map creation fails.
    """
    try:
        os.makedirs(MAPS_DIR, exist_ok=True)

        lat = session_data.get("latitude")
        lon = session_data.get("longitude")

        if lat is None or lon is None:
            print("[Map] Coordinates missing — map not created.")
            return None

        # Build filename
        timestamp_str = session_data["timestamp"].strftime("%Y%m%d_%H%M%S")
        location_slug = _safe_filename(session_data.get("location_name", "dfw"))
        filename = f"map_{location_slug}_{timestamp_str}.html"
        filepath = os.path.join(MAPS_DIR, filename)

        # Create map centered on the user's location
        m = folium.Map(location=[lat, lon], zoom_start=12, tiles="OpenStreetMap")

        # Add marker with popup
        popup = folium.Popup(
            folium.IFrame(_popup_html(session_data), width=260, height=240),
            max_width=280,
        )
        folium.Marker(
            location=[lat, lon],
            popup=popup,
            tooltip=session_data.get("location_name", "Location"),
            icon=folium.Icon(color=_marker_color(session_data)),
        ).add_to(m)

        _add_legend(m)
        m.save(filepath)
        print(f"[Map] Saved: {filepath}")
        return filepath

    except Exception as e:
        print(f"[Map] Error creating map: {e}")
        return None


# ---------------------------------------------------------------------------
# CSV log path used by create_log_map()
# ---------------------------------------------------------------------------

_CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "outputs", "dfw_session_log.csv")
_LOG_MAP_FILENAME = "dfw_logged_locations_map.html"


def _log_popup_html(row):
    """Build the popup HTML for a single CSV row in the log map."""
    return f"""
    <div style="font-family: Arial, sans-serif; font-size: 13px; min-width: 220px;">
      <b style="font-size: 14px;">{row.get("location_name", "Unknown")}</b>
      <hr style="margin: 4px 0;">

      <b>Session</b><br>
      Date/Time: {row.get("timestamp", "N/A")}<br>
      <br>

      <b>Air Quality</b><br>
      AQI: {row.get("aqi_value", "N/A")} — {row.get("aqi_category", "N/A")}<br>
      <br>

      <b>Heat</b><br>
      Heat Index: {row.get("heat_index_f", "N/A")}°F<br>
      Heat Risk: {row.get("heat_risk", "N/A")}<br>
      <br>

      <b>Risk Assessment</b><br>
      Environmental Compound Risk: {row.get("environmental_compound_risk", "N/A")}<br>
      Personalized Caution Level: {row.get("personalized_caution", "N/A")}<br>
    </div>
    """.strip()


def create_log_map():
    """
    Read outputs/dfw_session_log.csv and plot every logged session that has
    valid coordinates on a single folium map.

    Marker color is based on Environmental Compound Risk:
        Low       -> green
        Moderate  -> orange
        High      -> red
        Very High -> purple
        other     -> blue

    The map is saved to maps/dfw_logged_locations_map.html (fixed filename,
    overwritten each time this function runs).

    Returns:
        str: Full path to the saved HTML file.
             Returns None if the CSV is missing, empty, or an error occurs.
    """
    try:
        if not os.path.isfile(_CSV_PATH):
            print(f"[Log Map] CSV not found: {_CSV_PATH}")
            return None

        # Read all rows that have usable coordinates
        valid_rows = []
        with open(_CSV_PATH, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    lat = float(row["latitude"])
                    lon = float(row["longitude"])
                    valid_rows.append((lat, lon, row))
                except (ValueError, KeyError):
                    continue

        if not valid_rows:
            print("[Log Map] No rows with valid coordinates found in CSV.")
            return None

        # Fit the map to the bounding box of all plotted points
        lats = [r[0] for r in valid_rows]
        lons = [r[1] for r in valid_rows]
        bounds = [[min(lats), min(lons)], [max(lats), max(lons)]]

        m = folium.Map(tiles="OpenStreetMap")
        m.fit_bounds(bounds)

        for lat, lon, row in valid_rows:
            popup = folium.Popup(
                folium.IFrame(_log_popup_html(row), width=260, height=250),
                max_width=280,
            )
            folium.Marker(
                location=[lat, lon],
                popup=popup,
                tooltip=row.get("location_name", "Location"),
                icon=folium.Icon(color=_COMPOUND_RISK_COLORS.get(
                    row.get("environmental_compound_risk", ""), "blue"
                )),
            ).add_to(m)

        os.makedirs(MAPS_DIR, exist_ok=True)
        filepath = os.path.join(MAPS_DIR, _LOG_MAP_FILENAME)
        _add_legend(m)
        m.save(filepath)

        print(f"[Log Map] {len(valid_rows)} location(s) plotted.")
        print(f"[Log Map] Saved: {filepath}")
        return filepath

    except Exception as e:
        print(f"[Log Map] Error: {e}")
        return None
