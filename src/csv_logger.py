# csv_logger.py
# Appends one row of session data to the cumulative CSV log in the outputs/ folder.
# Creates the CSV file with headers if it does not already exist.
# Each program run adds one row, so the file builds up over time.


import os
import csv
from datetime import datetime

# Path to the CSV log file
OUTPUTS_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
CSV_FILENAME = "dfw_session_log.csv"
CSV_FILEPATH = os.path.join(OUTPUTS_DIR, CSV_FILENAME)

# Column headers — must match the keys used in log_session() below
CSV_HEADERS = [
    "timestamp",
    "location_input",
    "location_name",
    "latitude",
    "longitude",
    "aqi_value",
    "aqi_category",
    "aqi_risk",
    "dominant_pollutant",
    "temperature_f",
    "relative_humidity",
    "heat_index_f",
    "heat_risk",
    "environmental_compound_risk",
    "personalized_caution",
    "health_profile_number",
    "health_label",
    "activity_level_number",
    "activity_label",
    "recommendation_tier",
    "tier_title",
]


def log_session(session_data):
    """
    Append one row to the cumulative CSV session log.

    If the CSV file does not exist yet, it is created with a header row first.
    If it already exists, the row is appended without rewriting the header.

    Parameters:
        session_data (dict): The complete session dictionary assembled by main.py.

    Returns:
        str: Path to the CSV file.
             Returns None if writing failed.
    """
    try:
        os.makedirs(OUTPUTS_DIR, exist_ok=True)

        # Check whether the file already exists (to decide if headers are needed)
        file_exists = os.path.isfile(CSV_FILEPATH)

        with open(CSV_FILEPATH, "a", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=CSV_HEADERS)

            # Write headers only for a new file
            if not file_exists:
                writer.writeheader()

            # Build the row from session_data
            row = {
                "timestamp":             session_data["timestamp"].strftime("%Y-%m-%d %H:%M:%S"),
                "location_input":        session_data.get("location_raw", ""),
                "location_name":         session_data.get("location_name", ""),
                "latitude":              session_data.get("latitude", ""),
                "longitude":             session_data.get("longitude", ""),
                "aqi_value":             session_data.get("aqi_value", ""),
                "aqi_category":          session_data.get("aqi_category", ""),
                "aqi_risk":              session_data.get("aqi_risk", ""),
                "dominant_pollutant":    session_data.get("dominant_pollutant", ""),
                "temperature_f":         session_data.get("temperature_f", ""),
                "relative_humidity":     session_data.get("relative_humidity", ""),
                "heat_index_f":          session_data.get("heat_index_f", ""),
                "heat_risk":                  session_data.get("heat_risk", ""),
                "environmental_compound_risk": session_data.get("environmental_compound_risk", ""),
                "personalized_caution":        session_data.get("personalized_caution", ""),
                "health_profile_number":       session_data.get("health_profile", ""),
                "health_label":          session_data.get("health_label", ""),
                "activity_level_number": session_data.get("activity_level", ""),
                "activity_label":        session_data.get("activity_label", ""),
                "recommendation_tier":   session_data.get("tier_number", ""),
                "tier_title":            session_data.get("tier_title", ""),
            }

            writer.writerow(row)

        print(f"[CSV Log] Session recorded: {CSV_FILEPATH}")
        return CSV_FILEPATH

    except Exception as e:
        print(f"[CSV Log] Error writing to CSV: {e}")
        return None
