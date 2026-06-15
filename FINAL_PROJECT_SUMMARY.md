# DFW Environmental Health Risk Advisor
## A Python-Based Tool for Air Quality, Heat Stress, and Compound Exposure Recommendations

---

## 1. Problem Statement

Residents of large metropolitan areas routinely encounter broad air quality alerts and
regional heat advisories, but these area-wide summaries do not always convey the combined
risk posed by air pollution and heat at a specific location for a specific person planning a
specific activity. A person with asthma who intends to jog outdoors for two hours faces a
different level of risk than a healthy adult running a brief errand — even on the same day,
in the same city. Existing public-facing tools tend to present AQI or heat index as separate
indicators and do not adjust for the user's health profile or planned activity.

This project addresses that gap by building a Python-based advisory tool that combines
real-time EPA air quality data with real-time weather data, calculates the heat index using
the official National Weather Service equation, and applies a layered risk model to provide
location-specific, health-informed outdoor guidance for Dallas–Fort Worth residents.

---

## 2. Why Dallas–Fort Worth

The Dallas–Fort Worth Consolidated Metropolitan Statistical Area is one of the largest and
fastest-growing urban regions in the United States. It spans more than 9,000 square miles
and encompasses Dallas, Tarrant, Collin, Denton, Rockwall, Ellis, Kaufman, Parker, Johnson,
and Wise counties. The metro regularly experiences summer temperatures exceeding 100°F and
faces air quality challenges including ground-level ozone and fine particulate matter (PM2.5).

DFW was selected because:
- Its extreme summer heat makes heat index relevant for a large share of the year
- Its size and diversity mean that AQI conditions can differ significantly across the metro
- Its population includes large communities of outdoor workers, elderly residents, children,
  and people with chronic health conditions who are most affected by combined heat and
  air quality exposure
- It spans multiple counties with different AQI monitoring coverage, making the 25-mile
  AirNow search radius a meaningful parameter

---

## 3. Objective

The objective is to build a Python-based advisory system that:

- Retrieves real-time AQI data from the EPA AirNow API for a user-specified DFW location
- Retrieves real-time temperature and relative humidity from the Open-Meteo API
- Calculates the heat index using the National Weather Service Rothfusz regression equation
  (National Weather Service, n.d.-a)
- Classifies air quality risk using EPA AQI categories (U.S. EPA, n.d.-a)
- Classifies heat risk using NWS heat index danger thresholds (National Weather Service, n.d.-b)
- Combines both into a project-defined Environmental Compound Risk index
- Generates a Personalized Caution Level adjusted for the user's health profile and planned
  outdoor activity
- Delivers a recommendation through both a terminal interface and a Streamlit browser app
- Saves session data to a timestamped text report, a cumulative CSV log, and an
  interactive Folium map

---

## 4. Target Users

This tool is designed for:

- People with respiratory conditions such as asthma, COPD, or chronic bronchitis — EPA
  identifies this group as particularly sensitive to ozone and PM2.5 (U.S. EPA, n.d.-a)
- People with cardiovascular conditions such as heart disease or hypertension — also
  identified as a sensitive group by EPA (U.S. EPA, n.d.-a)
- Older adults (age 65 and over) — face elevated risk from both heat stress and air
  pollution (CDC, 2024; U.S. EPA, n.d.-a)
- Young children (under 13) — considered a sensitive group by EPA for air quality
  (U.S. EPA, n.d.-a) and at higher risk from heat exposure (CDC, 2024)
- Outdoor workers in construction, landscaping, agriculture, or other occupations with
  prolonged outdoor exposure
- Recreational athletes planning extended outdoor training or competition
- General DFW residents who want location-specific guidance before commuting, exercising,
  or spending extended time outdoors

---

## 5. Data Sources and APIs

| Source | Purpose | Registration |
|--------|---------|-------------|
| EPA AirNow API | Current AQI value, category, and dominant pollutant | Free key required |
| Open-Meteo API | Current temperature (°F) and relative humidity (%) | None required |
| Nominatim / geopy | Geocoding: city, ZIP, address, landmark → coordinates | None required |
| User input | Health profile and planned outdoor activity | N/A |

**AirNow** (https://docs.airnowapi.org/) is the official EPA data access platform for
real-time air quality observations from monitoring stations across the United States
(U.S. EPA, n.d.-b). This project queries the nearest station within 25 miles of the
user's location.

**Open-Meteo** (https://open-meteo.com/) is an open-source weather API that provides
real-time and historical meteorological data including temperature and relative humidity
(Open-Meteo, n.d.). No API key or registration is required.

**Nominatim** is the geocoding service for OpenStreetMap, accessed through the geopy
Python library (OpenStreetMap contributors, n.d.; geopy, n.d.). It supports city names,
ZIP codes, full street addresses, and landmark names.

---

## 6. User Inputs

The application accepts location entry in four formats:

| Format | Example |
|--------|---------|
| City name | `Dallas`, `Richardson, TX` |
| ZIP code | `75080` |
| Street address | `800 W Campbell Rd, Richardson, TX` |
| Landmark or place name | `University of Texas at Dallas` |

The geocoder checks a local DFW city and ZIP dictionary first (fast, no network call),
then falls back to Nominatim with DFW-viewbox biasing for unrecognized inputs.
Results are validated against the DFW bounding box before proceeding.

In addition, the user selects:

- **Health profile** (five options): general population, respiratory condition,
  cardiovascular condition, sensitive population (elderly or child), or
  multiple/heightened sensitivity
- **Planned outdoor activity** (five levels): brief errand (under 15 min), light activity
  (15–60 min), moderate activity (1–2 hr), vigorous exercise (2+ hr), or extended outdoor
  work (half day or more)

---

## 7. Python Workflow

```
User input
  location string, health profile (1–5), activity level (1–5)
        │
        ▼
Geocoding (src/geocoder.py)
  local DFW city/ZIP dictionary → Nominatim fallback (DFW-viewbox biased)
  → validate within DFW bounding box → (latitude, longitude, display_name)
        │
        ▼
AirNow API call (src/api_airnow.py)
  EPA AirNow endpoint → AQI value, AQI category, dominant pollutant
  → demo fallback (AQI 85, Moderate) if no key or call fails
        │
        ▼
Open-Meteo API call (src/api_weather.py)
  Open-Meteo current-weather endpoint → temperature (°F), relative humidity (%)
        │
        ▼
Heat index calculation (src/heat_index.py)
  NWS Rothfusz regression equation → heat index (°F)
        │
        ▼
AQI risk classification (src/risk_classifier.py)
  AQI value → EPA category → aqi_score (1–6)
        │
        ▼
Heat risk classification (src/risk_classifier.py)
  heat index (°F) → NWS threshold → heat_risk label → heat_score (1–5)
        │
        ▼
Environmental Compound Risk (src/risk_classifier.py)
  (aqi_score, heat_score) → project-defined lookup table → risk tier
  (Low / Moderate / High / Very High / Extreme)
  [project-defined — not an official EPA or NWS index; scores are not summed]
        │
        ▼
Personalized Caution Level (src/risk_classifier.py)
  compound index + health profile adjustment + activity adjustment
  → personalized_caution tier (Low through Extreme)
        │
        ▼
Recommendation text (src/recommender.py)
  personalized_index, health_profile, activity_level → tier title, base message,
  health context, activity guidance
        │
        ▼
Output
  ├── Terminal: formatted report (src/main.py)
  ├── Streamlit: browser interface (app.py)
  ├── Text report saved to outputs/ (src/report_writer.py)
  ├── CSV row appended to outputs/dfw_session_log.csv (src/csv_logger.py)
  └── Folium HTML map saved to maps/ (src/map_maker.py)
```

---

## 8. Heat Index Formula

The heat index is calculated using the Rothfusz regression equation, as documented by
the National Weather Service (National Weather Service, n.d.-a; Rothfusz, 1990):

```
HI = -42.379 + (2.04901523 × T) + (10.14333127 × RH)
   - (0.22475541 × T × RH) - (0.00683783 × T²)
   - (0.05481717 × RH²) + (0.00122874 × T² × RH)
   + (0.00085282 × T × RH²) - (0.00000199 × T² × RH²)
```

Where:
- **T** = air temperature in degrees Fahrenheit
- **RH** = relative humidity as a percentage

As a linear equation, the exact form implemented in code (from `src/heat_index.py`) is:

```
HI = -42.379
   + (2.04901523 * T)
   + (10.14333127 * RH)
   - (0.22475541 * T * RH)
   - (0.00683783 * T * T)
   - (0.05481717 * RH * RH)
   + (0.00122874 * T * T * RH)
   + (0.00085282 * T * RH * RH)
   - (0.00000199 * T * T * RH * RH)
```

The equation is most accurate when the computed heat index is above 80°F and relative
humidity is above 40%. Applicable ranges and adjustment conditions are defined in the NWS
technical documentation (National Weather Service, n.d.-a; Rothfusz, 1990). This formula
was not modified for this project.

---

## 9. AQI Classification

AQI categories follow the EPA Air Quality Index standard (U.S. EPA, n.d.-a; U.S. EPA, 2018):

| AQI Range | Category | General Meaning |
|-----------|----------|-----------------|
| 0 – 50 | Good | Air quality poses little or no risk |
| 51 – 100 | Moderate | Acceptable; unusually sensitive individuals may be affected |
| 101 – 150 | Unhealthy for Sensitive Groups | Sensitive groups may experience health effects |
| 151 – 200 | Unhealthy | General public may begin to experience health effects |
| 201 – 300 | Very Unhealthy | Health alert; serious effects possible for everyone |
| 301+ | Hazardous | Emergency conditions; serious effects for the entire population |

EPA defines sensitive groups for air quality purposes as people with lung disease (including
asthma), older adults, children, and people with heart and cardiovascular diseases
(U.S. EPA, n.d.-a).

---

## 10. Heat Risk Classification

Heat risk thresholds follow National Weather Service heat index guidance
(National Weather Service, n.d.-b):

| Heat Index | Risk Category | General Meaning |
|-----------|--------------|-----------------|
| Below 80°F | Low | No significant heat risk under ordinary conditions |
| 80 – 90°F | Caution | Fatigue possible with prolonged exposure and/or physical activity |
| 91 – 103°F | Extreme Caution | Heat cramps and heat exhaustion possible |
| 104 – 124°F | Danger | Heat cramps or exhaustion likely; heat stroke possible |
| 125°F or above | Extreme Danger | Heat stroke highly likely with continued exposure |

This classification was implemented verbatim from NWS guidance and was not modified for
this project.

---

## 11. Environmental Compound Risk

The **Environmental Compound Risk** is a **project-defined decision rule** created for
this course project. It is **not** an official classification by the EPA, NWS, NOAA, CDC,
or any other regulatory agency, and it has not been validated against clinical or
epidemiological data.

**How it works:**

Each AQI category is assigned a numeric score (1–6) and each heat risk category is
assigned a numeric score (1–5) in `src/risk_classifier.py`:

| AQI Category | Score |
|---|---|
| Good | 1 |
| Moderate | 2 |
| Unhealthy for Sensitive Groups | 3 |
| Unhealthy | 4 |
| Very Unhealthy | 5 |
| Hazardous | 6 |

| Heat Risk | Score |
|---|---|
| Low | 1 |
| Caution | 2 |
| Extreme Caution | 3 |
| Danger | 4 |
| Extreme Danger | 5 |

The two scores are **not** simply summed. Instead, they are passed to a project-defined
lookup table (`_base_compound_tier()` in `src/risk_classifier.py`) that maps each
(aqi_score, heat_score) pair to one of five compound risk tiers:

| Compound Risk Tier | Index |
|---|---|
| Low | 0 |
| Moderate | 1 |
| High | 2 |
| Very High | 3 |
| Extreme | 4 |

The lookup table applies non-linear thresholds that reflect the asymmetric nature of
compound exposure risk. For example: Good AQI (score 1) + Low heat (score 1) → Low;
Good AQI (score 1) + Danger heat (score 4) → High; Hazardous AQI (score 6) + any
heat score → Extreme.

The Environmental Compound Risk reflects only the AQI category and heat index — it does
not change based on the user's health profile or activity level. The rationale for combining
these two factors is based on the recognized public health principle that co-occurring
environmental stressors (elevated heat and elevated air pollution) can have additive or
synergistic effects on health outcomes (CDC, 2024; U.S. EPA, n.d.-a; National Weather
Service, n.d.-b). However, the specific scoring thresholds and tier boundaries used here
were defined by the project author for educational purposes.

---

## 12. Personalized Caution Level

The **Personalized Caution Level** begins from the Environmental Compound Risk index and
applies additional upward adjustments:

- **Health profile adjustment**: Users in sensitive groups (profiles 2–5: respiratory
  condition, cardiovascular condition, elderly/child, or multiple conditions) receive a
  one-tier increase in caution level. This is consistent with EPA guidance that these
  groups are affected at lower pollution levels (U.S. EPA, n.d.-a).
- **Activity adjustment**: Users planning vigorous exercise (level 4) or extended outdoor
  work (level 5) at Moderate or higher compound risk receive an additional one-tier increase,
  reflecting the increased breathing rate and extended exposure duration associated with
  sustained physical activity (CDC, 2024).

The final personalized level ranges from Low (Tier 0) to Extreme (Tier 4). This adjustment
does not alter the underlying AQI values, heat index, or official EPA/NWS categories — it
only affects the recommendation tier and personalized guidance text.

---

## 13. Outputs Produced

| Output | Location | Description |
|--------|----------|-------------|
| Terminal report | Console | Formatted session results printed to terminal |
| Streamlit browser interface | `http://localhost:8501` | Interactive browser app |
| Timestamped text report | `outputs/` | `.txt` file per session |
| CSV session log | `outputs/dfw_session_log.csv` | Cumulative log, one row per session |
| Single-location Folium map | `maps/` | HTML map with session popup, colored by risk |
| Multi-location log map | `maps/dfw_logged_locations_map.html` | All logged sessions on one map |
| DFW batch sampling CSV | `outputs/dfw_batch_environmental_risk.csv` | 92-location dataset |
| Interpolated heat index map | `maps/dfw_interp_heat_index.html` | Demonstration surface map |
| Interpolated AQI map | `maps/dfw_interp_aqi.html` | Demonstration surface map |
| Interpolated compound risk map | `maps/dfw_interp_compound_risk.html` | Demonstration surface map |
| Jupyter notebooks | `notebooks/` | Four end-to-end walkthrough notebooks |
| Testing summary | `TESTING_SUMMARY.md` | Test scenarios and heat boundary checks |

---

## 14. How This Project Differs from the Phoenix Reference

A reference project provided for workflow style (not content) addressed Phoenix, Arizona.
That reference focused primarily on PM2.5 and AQI readings from individual sensor stations,
applied IDW spatial interpolation across those stations, and generated personalized air
quality recommendations.

This DFW project extends the general concept independently in several ways:

- Adds a **heat index component** using the official NWS Rothfusz regression equation,
  which was not part of the reference approach
- Combines air quality and heat stress into a **compound environmental risk model**
  (the Environmental Compound Risk index)
- Adjusts for **health profile and activity level** to produce a Personalized Caution Level
- Uses the **EPA AirNow API** rather than a sensor network
- Covers the **Dallas–Fort Worth metro area** with 92 sampled locations across ten counties
- Provides a **Streamlit browser interface** in addition to a terminal workflow
- Supports flexible location input including **full street addresses and landmarks**
  via Nominatim geocoding
- Generates **interpolated spatial maps** for heat index, AQI, and compound risk

No language, code, structure, or output format was copied from the Phoenix reference.
All classification logic, risk scoring rules, and recommendation text were written
independently.

---

## 15. Limitations

- **AirNow spatial coverage**: AQI data are retrieved from the nearest EPA monitoring
  station within 25 miles. This may not reflect street-level exposure in neighborhoods
  without nearby monitors or in areas with localized pollution sources.
- **Weather data**: Open-Meteo provides API-based weather estimates. These may differ
  from hyperlocal conditions at the user's exact address, especially near bodies of water,
  urban heat islands, or other microclimate features.
- **Geocoding accuracy**: Address and landmark geocoding via Nominatim uses OpenStreetMap
  data. Precision varies by location and may differ from survey-grade or parcel-level
  coordinates.
- **Interpolation maps are demonstrations**: The interpolated surfaces in `maps/` are
  created from 92 sampled DFW locations using linear spatial interpolation. They are
  intended as a visualization exercise only. They are **not** official EPA or NWS
  regulatory maps and must not be used for regulatory or clinical health-decision purposes.
  Each map displays a disclaimer to this effect.
- **Compound risk is project-defined**: The Environmental Compound Risk classification has
  not been validated against epidemiological data or clinical standards. It is a
  student-designed scoring rule for educational purposes.
- **Not medical advice**: This tool does not provide medical diagnoses or clinical
  treatment recommendations. Users with health conditions should consult a licensed
  healthcare provider before making decisions about outdoor activity.

---

## 16. Future Improvements

- Integrate PurpleAir sensor network data for higher-resolution air quality mapping
  at the neighborhood level
- Apply official DFW county boundary shapefiles for spatial clipping and display
- Add time-series trend visualization for AQI and heat index over the day or week
- Expand ZIP code and neighborhood coverage to all DFW communities, including areas
  currently underrepresented in AirNow monitoring
- Add uncertainty notation and confidence bands to interpolated map surfaces
- Deploy the Streamlit app publicly on Streamlit Community Cloud
- Improve accessibility features and responsive layout for mobile devices
- Add multilingual output options to serve DFW's large Spanish-speaking population
- Incorporate heat-health early warning indicators aligned with current CDC or NOAA
  guidance for public communication

---

## References

Centers for Disease Control and Prevention. (2024). *Extreme heat*. U.S. Department of
Health and Human Services. https://www.cdc.gov/extreme-heat/

geopy development team. (n.d.). *geopy documentation*. Read the Docs.
https://geopy.readthedocs.io/en/stable/

National Weather Service, National Oceanic and Atmospheric Administration. (n.d.-a).
*The heat index equation*. Weather Prediction Center.
https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml

National Weather Service, National Oceanic and Atmospheric Administration. (n.d.-b).
*Heat index*. https://www.weather.gov/safety/heat-index

Open-Meteo. (n.d.). *Open-Meteo weather API documentation*. https://open-meteo.com/en/docs

OpenStreetMap contributors. (n.d.). *Nominatim*. https://nominatim.org/

Rothfusz, L. P. (1990). *The heat index 'equation' (or, more than you ever wanted to know
about heat index)*. NWS Technical Attachment SR 90-23. National Weather Service, Southern
Region Headquarters, Fort Worth, TX.
https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml

U.S. Environmental Protection Agency. (n.d.-a). *AQI basics*. AirNow.
https://www.airnow.gov/aqi/aqi-basics/

U.S. Environmental Protection Agency. (n.d.-b). *AirNow API*.
https://docs.airnowapi.org/

U.S. Environmental Protection Agency. (2018). *Technical assistance document for the
reporting of daily air quality — the Air Quality Index (AQI)* (EPA-454/B-18-007).
https://www.airnow.gov/sites/default/files/2020-05/aqi-technical-assistance-document-sept2018.pdf
