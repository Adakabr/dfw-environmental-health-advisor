# batch_collect_dfw.py
# Reads data/dfw_sample_locations.csv, fetches live AQI and weather for each
# location, calculates heat index and Environmental Compound Risk, and saves
# all results to outputs/dfw_batch_environmental_risk.csv.
#
# Run from the project root:
#   python src/batch_collect_dfw.py
#
# Notes:
#   - AQI uses a 0.5-second delay between calls to respect the AirNow rate limit.
#   - If no AirNow API key is found, the script runs in demo mode (AQI=85 for
#     every location). Demo output is still useful for testing interpolation.
#   - Weather data comes from Open-Meteo (no key required).
#   - Risk classification uses health_profile=1 (general population) as the
#     environmental baseline — no personalized adjustment is applied here.

import sys
import os
import csv
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from api_airnow import get_air_quality
from api_weather import get_weather
from heat_index import calculate_heat_index
from risk_classifier import classify_aqi_risk, classify_heat_risk, classify_compound_risk

SAMPLE_CSV  = os.path.join(os.path.dirname(__file__), "..", "data", "dfw_sample_locations.csv")
OUTPUT_CSV  = os.path.join(os.path.dirname(__file__), "..", "outputs", "dfw_batch_environmental_risk.csv")

AIRNOW_DELAY = 0.5  # seconds between AirNow calls (free tier rate limit)

OUTPUT_HEADERS = [
    "location_name",
    "county_or_area",
    "latitude",
    "longitude",
    "aqi_value",
    "aqi_category",
    "aqi_risk",
    "dominant_pollutant",
    "air_quality_source",
    "temperature_f",
    "relative_humidity",
    "heat_index_f",
    "heat_risk",
    "heat_score",
    "aqi_score",
    "environmental_compound_risk",
    "env_compound_index",
]


def run_batch():
    """
    Run the full batch data collection for all DFW sample locations.

    Returns:
        str: Path to the output CSV, or None on failure.
    """
    if not os.path.isfile(SAMPLE_CSV):
        print(f"[Batch] Sample locations file not found: {SAMPLE_CSV}")
        return None

    locations = []
    with open(SAMPLE_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            locations.append(row)

    total = len(locations)
    estimate_min = int(total * AIRNOW_DELAY // 60)
    print(f"[Batch] {total} locations to process.")
    print(f"[Batch] Estimated time: {estimate_min}–{estimate_min + 2} minutes (API calls + rate limiting).")
    print(f"[Batch] Started: {datetime.now().strftime('%H:%M:%S')}\n")

    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)

    results = []
    delay = AIRNOW_DELAY  # may be set to 0 if demo mode detected

    for i, loc in enumerate(locations, 1):
        name   = loc.get("location_name", f"Location {i}")
        county = loc.get("county_or_area", "")

        try:
            lat = float(loc["latitude"])
            lon = float(loc["longitude"])
        except (ValueError, KeyError):
            print(f"  [{i:>2}/{total}] {name}: invalid coordinates — skipped.")
            continue

        print(f"  [{i:>2}/{total}] {name}...", end=" ", flush=True)

        # --- Air quality ---
        aq = get_air_quality(lat, lon)
        if aq is None:
            aq = {
                "aqi_value":          0,
                "aqi_category":       "Data Unavailable",
                "dominant_pollutant": "N/A",
                "source":             "API error",
            }

        # Detect demo mode on the first successful call and skip delays
        if i == 1 and aq.get("source") == "Demo data - not real-time":
            print("\n[Batch] No AirNow API key found — running in DEMO MODE.")
            print("[Batch] AQI will be 85 (Moderate) for every location.")
            print("[Batch] Weather and heat index will still vary by location.\n")
            delay = 0

        # --- Weather ---
        wx = get_weather(lat, lon)
        if wx is None:
            wx = {"temperature_f": 70.0, "relative_humidity": 50.0}

        # --- Heat index and classification ---
        hi          = calculate_heat_index(wx["temperature_f"], wx["relative_humidity"])
        aq_result   = classify_aqi_risk(aq["aqi_value"])
        heat_result = classify_heat_risk(hi, 1)  # health_profile=1: general population baseline
        comp_result = classify_compound_risk(aq_result["aqi_score"], heat_result["heat_score"])

        results.append({
            "location_name":              name,
            "county_or_area":             county,
            "latitude":                   lat,
            "longitude":                  lon,
            "aqi_value":                  aq["aqi_value"],
            "aqi_category":               aq["aqi_category"],
            "aqi_risk":                   aq_result["aqi_risk"],
            "dominant_pollutant":         aq["dominant_pollutant"],
            "air_quality_source":         aq.get("source", "AirNow (EPA)"),
            "temperature_f":              wx["temperature_f"],
            "relative_humidity":          wx["relative_humidity"],
            "heat_index_f":               hi,
            "heat_risk":                  heat_result["heat_risk"],
            "heat_score":                 heat_result["heat_score"],
            "aqi_score":                  aq_result["aqi_score"],
            "environmental_compound_risk": comp_result["env_compound_risk"],
            "env_compound_index":          comp_result["env_compound_index"],
        })

        print(
            f"AQI={aq['aqi_value']} ({aq['aqi_category']}), "
            f"HI={hi}°F ({heat_result['heat_risk']}), "
            f"Risk={comp_result['env_compound_risk']}"
        )

        if i < total and delay > 0:
            time.sleep(delay)

    # --- Write output CSV ---
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_HEADERS)
        writer.writeheader()
        writer.writerows(results)

    print(f"\n[Batch] {len(results)}/{total} locations processed successfully.")
    print(f"[Batch] Results saved to: {OUTPUT_CSV}")
    print(f"[Batch] Finished: {datetime.now().strftime('%H:%M:%S')}")
    return OUTPUT_CSV


if __name__ == "__main__":
    run_batch()
