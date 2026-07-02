# app.py
# Streamlit browser interface for the DFW Environmental Health Risk Advisor.
#
# Run from the project root:
#   streamlit run app.py
#
# The existing terminal version (python src/main.py) is unchanged.
# This file reuses all src/ modules directly.

import sys
import os
from datetime import datetime

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from geocoder import get_coordinates
from api_airnow import get_air_quality
import api_airnow
from api_weather import get_weather
from heat_index import calculate_heat_index
from risk_classifier import (
    classify_aqi_risk,
    classify_heat_risk,
    classify_compound_risk,
    classify_personalized_caution,
)
from recommender import get_recommendation
from report_writer import write_report
from csv_logger import log_session
from map_maker import create_map


# ---------------------------------------------------------------------------
# Input labels
# ---------------------------------------------------------------------------

HEALTH_PROFILE_LABELS = {
    1: "No known health conditions (general population)",
    2: "Respiratory condition (asthma, COPD, or similar)",
    3: "Cardiovascular condition (heart disease, hypertension)",
    4: "Elderly (65+) or young child (under 13)",
    5: "Multiple conditions or heightened sensitivity",
}

ACTIVITY_LABELS = {
    1: "Brief errand (less than 15 minutes outdoors)",
    2: "Light activity — walking, yard work (15–60 min)",
    3: "Moderate activity — jogging, cycling (1–2 hours)",
    4: "Vigorous exercise — running, sports (2+ hours)",
    5: "Extended outdoor work (half day or more)",
}

# Streamlit callout function for each compound risk tier (index 0–4)
_TIER_CALLOUT = [st.success, st.info, st.warning, st.error, st.error]


# ---------------------------------------------------------------------------
# Helper: color-coded risk badge
# ---------------------------------------------------------------------------

def _risk_badge(label):
    """Display a Streamlit callout box color-coded to the risk label."""
    if label == "Low":
        st.success(label)
    elif label == "Moderate":
        st.info(label)
    elif label == "High":
        st.warning(label)
    else:
        st.error(label)


# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="DFW Environmental Health Risk Advisor",
    layout="centered",
)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.title("DFW Environmental Health Risk Advisor")
st.markdown(
    "Real-time outdoor health guidance for the **Dallas–Fort Worth metro area**. "
    "Enter a DFW location and your personal profile to receive an air quality report, "
    "heat index calculation, compound risk assessment, and a personalized outdoor "
    "activity recommendation."
)
st.caption(
    "Data: EPA AirNow (air quality) · Open-Meteo (temperature and humidity) · "
    "NWS Rothfusz equation (heat index)"
)

st.info(
    "**Important:** This tool is for educational and demonstration purposes only. "
    "It is not medical advice and is not an official EPA, NWS, NOAA, or CDC warning "
    "product. The Environmental Compound Risk is a project-defined decision rule, not "
    "an official regulatory index. During emergencies, severe air quality events, or "
    "extreme heat events, consult official sources such as AirNow (airnow.gov), "
    "NWS (weather.gov), or your local emergency management agency."
)

st.divider()

with st.expander("What do these risk levels mean?"):
    st.markdown(
        "**AQI Category** follows the EPA/AirNow Air Quality Index scale. "
        "Higher AQI values indicate greater concern for public health.\n\n"
        "**Heat Risk** is based on the calculated heat index (apparent temperature), "
        "mapped to NWS heat index thresholds.\n\n"
        "**Environmental Compound Risk** is a project-defined index that combines "
        "the AQI category and the heat risk level using a lookup table. "
        "It reflects only current outdoor conditions and does not adjust for "
        "individual health status or planned activity.\n\n"
        "**Personalized Caution Level** starts from the Environmental Compound Risk "
        "and adjusts upward based on your selected health profile and planned outdoor "
        "activity. It does not change the official AQI category or heat-risk category — "
        "it adjusts only your personal recommendation tier."
    )

with st.expander("Data sources used"):
    st.markdown(
        "- **Air quality:** EPA AirNow API — real-time AQI, category, and dominant "
        "pollutant from the nearest monitoring station (https://docs.airnowapi.org/)\n"
        "- **Temperature and humidity:** Open-Meteo — current temperature (°F) and "
        "relative humidity (https://open-meteo.com/)\n"
        "- **Geocoding:** Nominatim via geopy — city names, ZIP codes, street addresses, "
        "and landmarks (https://nominatim.org/)\n"
        "- **Heat index formula:** NWS Rothfusz regression equation "
        "(https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml)"
    )


# ---------------------------------------------------------------------------
# Input section
# ---------------------------------------------------------------------------

st.subheader("Your Information")

location_raw = st.text_input(
    "DFW Location",
    placeholder="Dallas, 75080, 800 W Campbell Rd Richardson TX, or University of Texas at Dallas",
    help=(
        "Enter a city name, ZIP code, street address, or landmark in the "
        "Dallas–Fort Worth metro area. "
        "Examples: Dallas, 75080, 800 W Campbell Rd Richardson TX, "
        "University of Texas at Dallas, Fort Worth, Frisco, 75201."
    ),
)

health_profile = st.selectbox(
    "Health profile",
    options=list(HEALTH_PROFILE_LABELS.keys()),
    format_func=lambda x: HEALTH_PROFILE_LABELS[x],
    help="Choose the profile that best describes your current health status.",
)

activity_level = st.selectbox(
    "Planned outdoor activity",
    options=list(ACTIVITY_LABELS.keys()),
    format_func=lambda x: ACTIVITY_LABELS[x],
    help="Choose the type of outdoor activity you are planning today.",
)

run = st.button(
    "Run Environmental Health Assessment",
    type="primary",
    use_container_width=True,
)


# ---------------------------------------------------------------------------
# Assessment — runs when button is clicked
# ---------------------------------------------------------------------------

if run:

    if not location_raw.strip():
        st.warning("Please enter a DFW location before running the assessment.")
        st.stop()

    # Step 1: Geocode
    with st.spinner("Looking up coordinates for your location..."):
        try:
            lat, lon, location_name = get_coordinates(location_raw.strip())
        except ValueError as e:
            st.error(f"Location not found: {e}")
            st.stop()

    # Step 2: Air quality
    with st.spinner("Fetching air quality data from AirNow..."):
        air_quality = get_air_quality(lat, lon)
        # get_air_quality() always returns a dict; None is no longer possible.

    # Step 3: Weather
    with st.spinner("Fetching temperature and humidity from Open-Meteo..."):
        weather = get_weather(lat, lon)
        if weather is None:
            weather = {
                "temperature_f":    70.0,
                "temperature_c":    21.1,
                "relative_humidity": 50.0,
            }

    # Steps 4–7: Calculate and classify
    heat_index_f   = calculate_heat_index(weather["temperature_f"], weather["relative_humidity"])
    aqi_result     = classify_aqi_risk(air_quality["aqi_value"])
    heat_result    = classify_heat_risk(heat_index_f, health_profile)
    comp_result    = classify_compound_risk(aqi_result["aqi_score"], heat_result["heat_score"])
    pers_result    = classify_personalized_caution(
                         comp_result["env_compound_index"], health_profile, activity_level)
    recommendation = get_recommendation(
                         pers_result["personalized_index"], health_profile, activity_level)

    # Assemble session_data — same structure as main.py
    session_data = {
        "timestamp":                   datetime.now(),
        "location_raw":                location_raw.strip(),
        "location_name":               location_name,
        "latitude":                    lat,
        "longitude":                   lon,
        "aqi_value":                   air_quality["aqi_value"],
        "aqi_category":                air_quality["aqi_category"],
        "aqi_risk":                    aqi_result["aqi_risk"],
        "dominant_pollutant":          air_quality["dominant_pollutant"],
        "air_quality_source":          air_quality.get("source", "AirNow (EPA)"),
        "temperature_f":               weather["temperature_f"],
        "relative_humidity":           weather["relative_humidity"],
        "heat_index_f":                heat_index_f,
        "heat_risk":                   heat_result["heat_risk"],
        "heat_description":            heat_result["heat_description"],
        "environmental_compound_risk": comp_result["env_compound_risk"],
        "env_compound_index":          comp_result["env_compound_index"],
        "personalized_caution":        pers_result["personalized_caution"],
        "personalized_index":          pers_result["personalized_index"],
        "health_profile":              health_profile,
        "health_label":                HEALTH_PROFILE_LABELS[health_profile],
        "activity_level":              activity_level,
        "activity_label":              ACTIVITY_LABELS[activity_level],
        "tier_number":                 recommendation["tier_number"],
        "tier_title":                  recommendation["tier_title"],
        "full_recommendation":         recommendation["full_text"],
    }

    # -----------------------------------------------------------------------
    # Results display
    # -----------------------------------------------------------------------

    st.divider()
    st.subheader(f"Results for {location_name}")
    st.caption(
        f"{lat:.4f}° N, {abs(lon):.4f}° W  ·  "
        f"{session_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}"
    )

    # --- Air Quality ---
    st.markdown("##### Air Quality")

    # Show any AirNow error before the metrics so the user understands the data
    _aq_error = air_quality.get("error_detail")
    if _aq_error:
        st.warning(
            f"AirNow could not retrieve real-time data: **{_aq_error}**. "
            "Demo AQI (85, Moderate, PM2.5) is shown below so the rest of "
            "the assessment can still run."
        )

    c1, c2, c3 = st.columns(3)
    c1.metric("AQI Value", air_quality["aqi_value"])
    c2.metric("AQI Category", air_quality["aqi_category"])
    c3.metric("Dominant Pollutant", air_quality["dominant_pollutant"])
    st.caption(f"Source: {air_quality.get('source', 'AirNow (EPA)')}")

    # Collapsible diagnostic panel — never reveals the key value
    with st.expander("AirNow API diagnostics"):
        # 1 & 2 — paths
        _diag_root = os.path.dirname(os.path.abspath(__file__))
        _diag_env  = os.path.join(_diag_root, ".env")
        st.write(f"**1. Project root path:** `{_diag_root}`")
        st.write(f"**2. Expected `.env` path:** `{_diag_env}`")

        # 3 — does the file exist on disk?
        _env_exists = os.path.isfile(_diag_env)
        st.write(f"**3. `.env` file exists on disk:** `{_env_exists}`")

        # 4 — is the key in the raw OS environment (set before this process started
        #        or written by load_dotenv)?
        _in_environ = "AIRNOW_API_KEY" in os.environ
        st.write(f"**4. `AIRNOW_API_KEY` present in `os.environ`:** `{_in_environ}`")

        # 5 — does os.getenv return a non-empty value?
        _via_getenv = bool(os.getenv("AIRNOW_API_KEY"))
        st.write(f"**5. `os.getenv('AIRNOW_API_KEY')` is set:** `{_via_getenv}`")

        # 6 — key status derived from environment + actual API result
        _aq_source = air_quality.get("source", "")
        _key_active = _via_getenv and _aq_source == "AirNow (EPA)"
        st.write(f"**6. API key active (env set + live data returned):** `{_key_active}`")

        # 7 — what source label did get_air_quality() actually return this run?
        st.write(f"**7. Air quality source (this run):** `{_aq_source or 'not returned'}`")

        st.caption(f"`api_airnow` module loaded from: `{api_airnow.__file__}`")

        if not _via_getenv:
            st.info(
                "No API key found in the environment. "
                "**Local:** add `AIRNOW_API_KEY=your_key` to `.env` in the project root. "
                "**Streamlit Cloud:** add `AIRNOW_API_KEY` in the app Secrets dashboard. "
                "Register free at https://docs.airnowapi.org/"
            )

    # --- Heat Conditions ---
    st.markdown("##### Heat Conditions")
    c4, c5, c6, c7 = st.columns(4)
    c4.metric("Temperature", f"{weather['temperature_f']}°F")
    c5.metric("Humidity", f"{weather['relative_humidity']}%")
    c6.metric("Heat Index", f"{heat_index_f}°F")
    c7.metric("Heat Risk", heat_result["heat_risk"])

    # --- Risk Assessment ---
    st.markdown("##### Risk Assessment")
    rc1, rc2 = st.columns(2)

    with rc1:
        st.markdown("**Environmental Compound Risk**")
        st.caption("Based on AQI and heat index only — no personal adjustment")
        _risk_badge(comp_result["env_compound_risk"])

    with rc2:
        st.markdown("**Personalized Caution Level**")
        st.caption("Adjusted for your health profile and planned activity")
        _risk_badge(pers_result["personalized_caution"])

    # --- Your Profile ---
    st.markdown("##### Your Profile")
    st.markdown(
        f"- **Health profile:** {HEALTH_PROFILE_LABELS[health_profile]}\n"
        f"- **Planned activity:** {ACTIVITY_LABELS[activity_level]}"
    )

    # --- Recommendation ---
    st.markdown(f"##### Recommendation — {recommendation['tier_title']}")

    callout = _TIER_CALLOUT[pers_result["personalized_index"]]
    callout(recommendation["base_message"])
    st.markdown(f"**Health note:** {recommendation['health_context']}")
    st.markdown(f"**Activity guidance:** {recommendation['activity_guidance']}")

    # --- Location Map ---
    st.markdown("##### Location Map")
    map_path = create_map(session_data)
    if map_path and os.path.isfile(map_path):
        with open(map_path, "r", encoding="utf-8") as f:
            map_html = f.read()
        st.components.v1.html(map_html, height=430, scrolling=False)
    else:
        st.info("Map could not be generated for this session.")

    # --- Save files ---
    report_path = write_report(session_data)
    log_session(session_data)

    st.divider()
    st.markdown("##### Saved Files")
    scol1, scol2 = st.columns(2)
    with scol1:
        if report_path:
            st.success(f"Report saved: `{os.path.basename(report_path)}`")
            try:
                with open(report_path, "r", encoding="utf-8") as _rf:
                    _report_text = _rf.read()
                st.download_button(
                    label="Download text report",
                    data=_report_text,
                    file_name=os.path.basename(report_path),
                    mime="text/plain",
                )
            except Exception:
                pass
        else:
            st.warning("Text report could not be saved.")
    with scol2:
        st.success("Session logged to `dfw_session_log.csv`")
