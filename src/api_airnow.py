# api_airnow.py
# Retrieves current air quality data from the EPA AirNow API.
#
# Key loading — two sources are tried in order:
#   1. Local development: add AIRNOW_API_KEY to .env in the project root.
#      Copy .env.example to .env, then fill in your key.
#      Never commit .env to GitHub.
#   2. Streamlit Community Cloud: set AIRNOW_API_KEY in the app's Secrets
#      section on share.streamlit.io. No .env file is needed there.
#
# Registration: https://docs.airnowapi.org/
# AirNow documentation: https://docs.airnowapi.org/


import os
import requests
from dotenv import load_dotenv

# --- Source 1: .env file (local development) --------------------------------
# __file__ is src/api_airnow.py, so the project root is one level up.
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(_project_root, ".env"))
AIRNOW_API_KEY = os.getenv("AIRNOW_API_KEY")

# --- Source 2: Streamlit secrets (Streamlit Community Cloud) ----------------
# Only attempted when the key was not found in .env.  The try/except lets
# src/main.py (terminal workflow) run without Streamlit installed — any
# import or runtime error is silently ignored and demo mode takes over.
if not AIRNOW_API_KEY:
    try:
        import streamlit as st
        AIRNOW_API_KEY = st.secrets["AIRNOW_API_KEY"]
    except Exception:
        pass  # Not in a Streamlit context, or secret not configured

# Importable status flag — True if a key was found from either source.
# Never exposes the key value itself.
AIRNOW_KEY_LOADED = bool(AIRNOW_API_KEY)

# AirNow endpoint for current observations by latitude/longitude
AIRNOW_URL = "https://www.airnowapi.org/aq/observation/latLong/current/"

# Search radius in miles around the user's location
SEARCH_RADIUS_MILES = 25


def _demo_fallback(error_detail):
    """
    Return demo AQI data when a live API call fails.

    The caller can inspect error_detail to show a human-readable reason.
    AQI=85/Moderate is used so downstream classification still runs normally.
    """
    return {
        "aqi_value":          85,
        "aqi_category":       "Moderate",
        "dominant_pollutant": "PM2.5",
        "reporting_area":     "Demo",
        "source":             "Demo data — AirNow unavailable",
        "error_detail":       error_detail,
    }


def get_air_quality(latitude, longitude):
    """
    Fetch current AQI data from AirNow for the given coordinates.

    Sends a request to the AirNow API and returns the highest AQI value
    found across all reported pollutants at the nearest monitoring station.

    Parameters:
        latitude (float): Latitude of the user's location.
        longitude (float): Longitude of the user's location.

    Returns:
        dict with keys:
            aqi_value (int): The current AQI number.
            aqi_category (str): EPA category name (e.g., "Moderate").
            dominant_pollutant (str): Pollutant driving the AQI (e.g., "O3").
            reporting_area (str): City or area name from the monitoring station.
            source (str): "AirNow (EPA)" for live data, or
                          "Demo data - not real-time" when no key is set.
        Returns None only if a live API call fails after a key is present.
    """

    if not AIRNOW_API_KEY:
        # No key found — run in demo mode so the rest of the program still works.
        # Demo AQI value (85, Moderate) is a plausible mid-range DFW reading.
        print("\n[AirNow] API key not found. Using demo AQI data for testing only.")
        print("  Local: copy .env.example to .env and add AIRNOW_API_KEY=your_key")
        print("  Streamlit Cloud: add AIRNOW_API_KEY in the app Secrets dashboard")
        print("  Register free at: https://docs.airnowapi.org/")
        return {
            "aqi_value":          85,
            "aqi_category":       "Moderate",
            "dominant_pollutant": "PM2.5",
            "reporting_area":     "Demo",
            "source":             "Demo data - not real-time",
        }

    params = {
        "format": "application/json",
        "latitude": latitude,
        "longitude": longitude,
        "distance": SEARCH_RADIUS_MILES,
        "API_KEY": AIRNOW_API_KEY,
    }

    try:
        print("\n[AirNow] Fetching air quality data...")
        response = requests.get(AIRNOW_URL, params=params, timeout=15)

        if response.status_code != 200:
            msg = f"HTTP {response.status_code} from AirNow API"
            print(f"[AirNow] Error: {msg}.")
            return _demo_fallback(msg)

        data = response.json()

        if not data:
            msg = "No monitoring data found within 25 miles of this location"
            print(f"[AirNow] {msg}.")
            print("  The nearest EPA monitor may be outside the search radius.")
            return _demo_fallback(msg)

        # AirNow returns one entry per pollutant; find the one with the highest AQI
        best_entry = max(data, key=lambda x: x.get("AQI", 0))

        aqi_value = best_entry.get("AQI", 0)
        aqi_category = best_entry.get("Category", {}).get("Name", "Unknown")
        dominant_pollutant = best_entry.get("ParameterName", "Unknown")
        reporting_area = best_entry.get("ReportingArea", "Unknown")

        print(f"[AirNow] Data received from: {reporting_area}")
        print(f"[AirNow] AQI: {aqi_value} ({aqi_category}) — Pollutant: {dominant_pollutant}")

        return {
            "aqi_value":          aqi_value,
            "aqi_category":       aqi_category,
            "dominant_pollutant": dominant_pollutant,
            "reporting_area":     reporting_area,
            "source":             "AirNow (EPA)",
        }

    except requests.exceptions.ConnectionError:
        msg = "Could not connect to AirNow — check your internet connection"
        print(f"[AirNow] Error: {msg}.")
        return _demo_fallback(msg)

    except requests.exceptions.Timeout:
        msg = "AirNow request timed out after 15 seconds"
        print(f"[AirNow] Error: {msg}.")
        return _demo_fallback(msg)

    except Exception as e:
        msg = f"Unexpected error: {e}"
        print(f"[AirNow] {msg}")
        return _demo_fallback(msg)
