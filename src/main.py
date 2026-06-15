# main.py
# Entry point for the DFW Environmental Health Risk Advisor.
#
# Run this file to start the program:
#   python src/main.py
#
# Workflow:
#   1. Collect user inputs (location, health profile, activity)
#   2. Geocode the location to coordinates
#   3. Fetch air quality data from AirNow API
#   4. Fetch weather data from Open-Meteo API
#   5. Calculate heat index (NWS Rothfusz equation)
#   6. Classify AQI risk, heat risk, and compound risk
#   7. Generate personalized recommendation
#   8. Display formatted results in the terminal
#   9. Save text report to outputs/
#  10. Append row to CSV log in outputs/


import sys
import os
from datetime import datetime

# Add the src/ directory to the Python path so imports work
# regardless of which directory the user runs the script from
sys.path.insert(0, os.path.dirname(__file__))

from user_input import collect_all_inputs
from geocoder import get_coordinates
from api_airnow import get_air_quality
from api_weather import get_weather
from heat_index import calculate_heat_index
from risk_classifier import (classify_aqi_risk, classify_heat_risk,
                             classify_compound_risk, classify_personalized_caution)
from recommender import get_recommendation
from report_writer import write_report
from csv_logger import log_session
from map_maker import create_map


def display_results(session_data):
    """Print a formatted summary of all results to the terminal."""

    print("\n")
    print("=" * 65)
    print("  DFW ENVIRONMENTAL HEALTH RISK ADVISOR — RESULTS")
    print("=" * 65)
    print(f"  Location  : {session_data['location_name']}")
    print(f"  Date/Time : {session_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")

    print("\n" + "-" * 65)
    print("  AIR QUALITY")
    print("-" * 65)
    print(f"  AQI Value        : {session_data['aqi_value']}")
    print(f"  AQI Category     : {session_data['aqi_category']}")
    print(f"  Pollutant        : {session_data['dominant_pollutant']}")
    print(f"  Air Quality Risk : {session_data['aqi_risk']}")
    print(f"  AQ Data Source   : {session_data['air_quality_source']}")

    print("\n" + "-" * 65)
    print("  HEAT CONDITIONS")
    print("-" * 65)
    print(f"  Temperature      : {session_data['temperature_f']}°F")
    print(f"  Relative Humidity: {session_data['relative_humidity']}%")
    print(f"  Heat Index       : {session_data['heat_index_f']}°F")
    print(f"  Heat Risk        : {session_data['heat_risk']}")

    print("\n" + "-" * 65)
    print("  RISK ASSESSMENT")
    print("-" * 65)
    print(f"  Environmental Compound Risk : {session_data['environmental_compound_risk']}")
    print(f"    (based on AQI + heat only)")
    print(f"  Personalized Caution Level  : {session_data['personalized_caution']}")
    print(f"    (adjusted for your health profile and planned activity)")

    print("\n" + "-" * 65)
    print("  YOUR PROFILE")
    print("-" * 65)
    print(f"  Health Profile   : {session_data['health_label']}")
    print(f"  Planned Activity : {session_data['activity_label']}")

    print("\n" + "=" * 65)
    print(f"  RECOMMENDATION — {session_data['tier_title']}")
    print("=" * 65)
    print()

    # Print recommendation text with indentation
    for line in session_data["full_recommendation"].split("\n"):
        print("  " + line)

    print()
    print("=" * 65)


def main():
    """
    Run the full DFW Environmental Health Risk Advisor workflow.
    Returns the session_data dictionary for use in notebooks or testing.
    """

    # --- Step 1: Collect user inputs ---
    try:
        user_inputs = collect_all_inputs()
    except KeyboardInterrupt:
        print("\n\nProgram cancelled by user.")
        return None

    # --- Step 2: Geocode the location ---
    print("\n[Geocoder] Looking up coordinates for:", user_inputs["location_raw"])
    try:
        latitude, longitude, location_name = get_coordinates(user_inputs["location_raw"])
        print(f"[Geocoder] Found: {location_name} ({latitude:.4f}, {longitude:.4f})")
    except ValueError as e:
        print(f"\nLocation Error: {e}")
        return None

    # --- Step 3: Fetch air quality data ---
    air_quality = get_air_quality(latitude, longitude)

    if air_quality is None:
        # Only reached when a key IS set but the live API call itself failed.
        print("\nNote: Air quality data is unavailable due to an API error.")
        print("Using placeholder AQI of 0 to continue the session.")
        air_quality = {
            "aqi_value":          0,
            "aqi_category":       "Data Unavailable",
            "dominant_pollutant": "N/A",
            "reporting_area":     "N/A",
            "source":             "Unavailable - API error",
        }

    # --- Step 4: Fetch weather data ---
    weather = get_weather(latitude, longitude)

    if weather is None:
        print("\nNote: Weather data is unavailable.")
        print("Using placeholder values (70°F, 50% RH) to continue.")
        weather = {
            "temperature_f": 70.0,
            "temperature_c": 21.1,
            "relative_humidity": 50.0,
        }

    # --- Step 5: Calculate heat index ---
    heat_index_f = calculate_heat_index(
        weather["temperature_f"],
        weather["relative_humidity"]
    )
    print(f"\n[Heat Index] Calculated: {heat_index_f}°F")

    # --- Step 6: Classify risks ---
    aqi_result      = classify_aqi_risk(air_quality["aqi_value"])
    heat_result     = classify_heat_risk(heat_index_f, user_inputs["health_profile"])
    compound_result = classify_compound_risk(
        aqi_result["aqi_score"],
        heat_result["heat_score"],
    )
    personal_result = classify_personalized_caution(
        compound_result["env_compound_index"],
        user_inputs["health_profile"],
        user_inputs["activity_level"],
    )

    # --- Step 7: Generate recommendation ---
    # Recommendation is always based on the Personalized Caution Level,
    # not the Environmental Compound Risk, so it reflects who the user is.
    recommendation = get_recommendation(
        personal_result["personalized_index"],
        user_inputs["health_profile"],
        user_inputs["activity_level"]
    )

    # --- Assemble session dictionary ---
    session_data = {
        "timestamp":           datetime.now(),
        "location_raw":        user_inputs["location_raw"],
        "location_name":       location_name,
        "latitude":            latitude,
        "longitude":           longitude,
        "aqi_value":                  air_quality["aqi_value"],
        "aqi_category":               air_quality["aqi_category"],
        "aqi_risk":                   aqi_result["aqi_risk"],
        "dominant_pollutant":         air_quality["dominant_pollutant"],
        "air_quality_source":         air_quality.get("source", "AirNow (EPA)"),
        "temperature_f":              weather["temperature_f"],
        "relative_humidity":          weather["relative_humidity"],
        "heat_index_f":               heat_index_f,
        "heat_risk":                  heat_result["heat_risk"],
        "heat_description":           heat_result["heat_description"],
        "environmental_compound_risk": compound_result["env_compound_risk"],
        "env_compound_index":         compound_result["env_compound_index"],
        "personalized_caution":       personal_result["personalized_caution"],
        "personalized_index":         personal_result["personalized_index"],
        "health_profile":             user_inputs["health_profile"],
        "health_label":               user_inputs["health_label"],
        "activity_level":             user_inputs["activity_level"],
        "activity_label":             user_inputs["activity_label"],
        "tier_number":                recommendation["tier_number"],
        "tier_title":                 recommendation["tier_title"],
        "full_recommendation":        recommendation["full_text"],
    }

    # --- Step 8: Display results ---
    display_results(session_data)

    # --- Step 9: Save text report ---
    write_report(session_data)

    # --- Step 10: Log to CSV ---
    log_session(session_data)

    # --- Step 11: Save map ---
    create_map(session_data)

    print("\nSession complete. Stay safe outside!\n")
    return session_data


# Run main() when the script is executed directly
if __name__ == "__main__":
    main()
