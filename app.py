# app.py
# Streamlit browser interface for the DFW Environmental Health Risk Advisor.
#
# Run from the project root:
#   streamlit run app.py
#
# The terminal version (python src/main.py) is unchanged.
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

try:
    from pdf_report import generate_pdf
    _PDF_AVAILABLE = True
except ImportError:
    _PDF_AVAILABLE = False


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

# Callout function for each compound risk tier index 0–4
_TIER_CALLOUT = [st.success, st.info, st.warning, st.error, st.error]


# ---------------------------------------------------------------------------
# Badge color maps
# ---------------------------------------------------------------------------

_RISK_BADGE_CSS = {
    "Low":       "background:#d4edda; color:#155724; border:1px solid #c3e6cb;",
    "Moderate":  "background:#fff3cd; color:#856404; border:1px solid #ffeeba;",
    "High":      "background:#f8d7da; color:#721c24; border:1px solid #f5c6cb;",
    "Very High": "background:#e8d5f5; color:#4b1a7c; border:1px solid #d1a8e8;",
    "Extreme":   "background:#d6c0c3; color:#491217; border:1px solid #bf9aa0;",
}

_AQI_BADGE_CSS = {
    "Good":                           "background:#d4edda; color:#155724; border:1px solid #c3e6cb;",
    "Moderate":                       "background:#fff9c4; color:#5c4a00; border:1px solid #ffe082;",
    "Unhealthy for Sensitive Groups": "background:#ffe0b2; color:#6d3b00; border:1px solid #ffcc80;",
    "Unhealthy":                      "background:#f8d7da; color:#721c24; border:1px solid #f5c6cb;",
    "Very Unhealthy":                 "background:#e8d5f5; color:#4b1a7c; border:1px solid #d1a8e8;",
    "Hazardous":                      "background:#d6c0c3; color:#491217; border:1px solid #bf9aa0;",
}

_HEAT_BADGE_CSS = {
    "Low":             "background:#d4edda; color:#155724; border:1px solid #c3e6cb;",
    "Caution":         "background:#fff9c4; color:#5c4a00; border:1px solid #ffe082;",
    "Extreme Caution": "background:#ffe0b2; color:#6d3b00; border:1px solid #ffcc80;",
    "Danger":          "background:#f8d7da; color:#721c24; border:1px solid #f5c6cb;",
    "Extreme Danger":  "background:#d6c0c3; color:#491217; border:1px solid #bf9aa0;",
}

_FALLBACK_BADGE = "background:#e9ecef; color:#333; border:1px solid #ced4da;"


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------

def _badge_html(label, style_map):
    """Return an inline HTML pill badge for the given label."""
    css = style_map.get(label, _FALLBACK_BADGE)
    return (
        f'<span style="display:inline-block; padding:5px 14px; border-radius:20px; '
        f'font-weight:600; font-size:0.9rem; {css}">{label}</span>'
    )


def _section_header(title):
    """Render a styled section heading with a blue left border."""
    st.markdown(
        f'<div style="font-size:1.05rem; font-weight:700; color:#1a1a2e; '
        f'padding:6px 0 6px 12px; border-left:4px solid #2b6cb0; '
        f'margin:20px 0 10px 0; line-height:1.3;">{title}</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="DFW Environmental Health Risk Advisor",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------

st.markdown("""
<style>
/* Tighten padding on small screens */
@media (max-width: 768px) {
    .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
}
/* Metric text sizing */
[data-testid="stMetricLabel"] p { font-size: 0.82rem !important; color: #555 !important; }
[data-testid="stMetricValue"]  { font-size: 1.35rem !important; }
/* Download buttons fill column width */
.stDownloadButton > button { width: 100%; }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.title("🌡️ DFW Environmental Health Risk Advisor")
st.markdown(
    "Real-time outdoor health guidance for the **Dallas–Fort Worth metro area**. "
    "Enter a DFW location and your profile to receive an air quality report, "
    "heat index assessment, and a personalized outdoor activity recommendation."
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

_section_header("Your Information")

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

col_a, col_b = st.columns(2)
with col_a:
    health_profile = st.selectbox(
        "Health profile",
        options=list(HEALTH_PROFILE_LABELS.keys()),
        format_func=lambda x: HEALTH_PROFILE_LABELS[x],
        help="Choose the profile that best describes your current health status.",
    )
with col_b:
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
                "temperature_f":     70.0,
                "temperature_c":     21.1,
                "relative_humidity": 50.0,
            }

    # Steps 4–7: Calculate and classify (no logic changes)
    heat_index_f   = calculate_heat_index(weather["temperature_f"], weather["relative_humidity"])
    aqi_result     = classify_aqi_risk(air_quality["aqi_value"])
    heat_result    = classify_heat_risk(heat_index_f, health_profile)
    comp_result    = classify_compound_risk(aqi_result["aqi_score"], heat_result["heat_score"])
    pers_result    = classify_personalized_caution(
                         comp_result["env_compound_index"], health_profile, activity_level)
    recommendation = get_recommendation(
                         pers_result["personalized_index"], health_profile, activity_level)

    # Assemble session_data — identical structure to main.py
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
    st.subheader(f"Results — {location_name}")
    st.caption(
        f"{lat:.4f}° N, {abs(lon):.4f}° W  ·  "
        f"{session_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}"
    )

    # --- Air Quality ---
    _section_header("Air Quality")

    _aq_error = air_quality.get("error_detail")
    if _aq_error:
        st.warning(
            f"AirNow could not retrieve real-time data: **{_aq_error}**. "
            "Demo AQI (85, Moderate, PM2.5) is shown below so the rest of "
            "the assessment can still run."
        )

    aq_c1, aq_c2, aq_c3 = st.columns(3)
    aq_c1.metric("AQI Value", air_quality["aqi_value"])
    with aq_c2:
        st.markdown("**AQI Category**")
        st.markdown(
            _badge_html(air_quality["aqi_category"], _AQI_BADGE_CSS),
            unsafe_allow_html=True,
        )
    aq_c3.metric("Dominant Pollutant", air_quality["dominant_pollutant"])
    st.caption(f"Source: {air_quality.get('source', 'AirNow (EPA)')}")

    # Collapsible diagnostic panel — never reveals the key value
    with st.expander("AirNow API diagnostics"):
        _diag_root = os.path.dirname(os.path.abspath(__file__))
        _diag_env  = os.path.join(_diag_root, ".env")
        st.write(f"**1. Project root path:** `{_diag_root}`")
        st.write(f"**2. Expected `.env` path:** `{_diag_env}`")
        _env_exists = os.path.isfile(_diag_env)
        st.write(f"**3. `.env` file exists on disk:** `{_env_exists}`")
        _in_environ = "AIRNOW_API_KEY" in os.environ
        st.write(f"**4. `AIRNOW_API_KEY` present in `os.environ`:** `{_in_environ}`")
        _via_getenv = bool(os.getenv("AIRNOW_API_KEY"))
        st.write(f"**5. `os.getenv('AIRNOW_API_KEY')` is set:** `{_via_getenv}`")
        _aq_source = air_quality.get("source", "")
        _key_active = _via_getenv and _aq_source == "AirNow (EPA)"
        st.write(f"**6. API key active (env set + live data returned):** `{_key_active}`")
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
    _section_header("Heat Conditions")
    hc1, hc2, hc3, hc4 = st.columns(4)
    hc1.metric("Temperature", f"{weather['temperature_f']}°F")
    hc2.metric("Humidity", f"{weather['relative_humidity']}%")
    hc3.metric("Heat Index", f"{heat_index_f}°F")
    with hc4:
        st.markdown("**Heat Risk**")
        st.markdown(
            _badge_html(heat_result["heat_risk"], _HEAT_BADGE_CSS),
            unsafe_allow_html=True,
        )

    # --- Risk Assessment — pure HTML two-card layout ---
    _section_header("Risk Assessment")
    _cr  = comp_result["env_compound_risk"]
    _pcl = pers_result["personalized_caution"]
    st.markdown(
        f"""
<div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:4px;">
  <div style="background:#f8f9fa; border:1px solid #e2e8f0;
              border-radius:8px; padding:16px 18px;">
    <div style="font-weight:700; font-size:0.95rem; margin-bottom:4px;">
      Environmental Compound Risk
    </div>
    <div style="font-size:0.8rem; color:#6b7280; margin-bottom:10px;">
      Based on AQI and heat index only — no personal adjustment
    </div>
    {_badge_html(_cr, _RISK_BADGE_CSS)}
  </div>
  <div style="background:#f8f9fa; border:1px solid #e2e8f0;
              border-radius:8px; padding:16px 18px;">
    <div style="font-weight:700; font-size:0.95rem; margin-bottom:4px;">
      Personalized Caution Level
    </div>
    <div style="font-size:0.8rem; color:#6b7280; margin-bottom:10px;">
      Adjusted for your health profile and planned activity
    </div>
    {_badge_html(_pcl, _RISK_BADGE_CSS)}
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # --- Your Profile ---
    _section_header("Your Profile")
    st.markdown(
        f"- **Health profile:** {HEALTH_PROFILE_LABELS[health_profile]}\n"
        f"- **Planned activity:** {ACTIVITY_LABELS[activity_level]}"
    )

    # --- Recommendation ---
    _section_header(f"Recommendation — {recommendation['tier_title']}")
    callout = _TIER_CALLOUT[pers_result["personalized_index"]]
    callout(recommendation["base_message"])
    st.markdown(f"**Health note:** {recommendation['health_context']}")
    st.markdown(f"**Activity guidance:** {recommendation['activity_guidance']}")

    # --- Location Map ---
    _section_header("Location Map")
    map_path = create_map(session_data)
    if map_path and os.path.isfile(map_path):
        with open(map_path, "r", encoding="utf-8") as f:
            map_html = f.read()
        st.components.v1.html(map_html, height=430, scrolling=False)
    else:
        st.info("Map could not be generated for this session.")

    # --- Save files and offer downloads ---
    report_path = write_report(session_data)
    log_session(session_data)

    st.divider()
    _section_header("Download Reports")

    dl1, dl2 = st.columns(2)

    with dl1:
        if report_path:
            st.success(f"Text report saved: `{os.path.basename(report_path)}`")
            try:
                with open(report_path, "r", encoding="utf-8") as _rf:
                    _report_text = _rf.read()
                st.download_button(
                    label="⬇ Download text report (.txt)",
                    data=_report_text,
                    file_name=os.path.basename(report_path),
                    mime="text/plain",
                    use_container_width=True,
                )
            except Exception:
                pass
        else:
            st.warning("Text report could not be saved.")

    with dl2:
        if _PDF_AVAILABLE:
            _pdf_filename = (
                f"dfw_health_report_"
                f"{session_data['timestamp'].strftime('%Y%m%d_%H%M%S')}.pdf"
            )
            try:
                _pdf_bytes = generate_pdf(session_data, recommendation)
                if _pdf_bytes:
                    st.success("PDF report ready.")
                    st.download_button(
                        label="⬇ Download PDF report (.pdf)",
                        data=_pdf_bytes,
                        file_name=_pdf_filename,
                        mime="application/pdf",
                        use_container_width=True,
                    )
                else:
                    st.warning("PDF could not be generated for this session.")
            except Exception as _pdf_err:
                st.warning(f"PDF generation failed: {_pdf_err}")
        else:
            st.info("PDF download not available (reportlab not installed).")

    st.caption("Session also logged to `outputs/dfw_session_log.csv`")
