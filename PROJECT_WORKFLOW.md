# DFW Environmental Health Risk Advisor — Full Workflow

This document describes every processing step from user input to final outputs.
The module responsible for each step is noted in parentheses.

---

## Step 1 — User Input Collection

**Module:** `src/user_input.py` (terminal) | `app.py` (Streamlit)

The user provides three inputs:

1. **Location** — entered as a city name, ZIP code, full street address, or landmark name.
   - Examples: `Dallas`, `75080`, `800 W Campbell Rd, Richardson, TX`,
     `University of Texas at Dallas`

2. **Health profile** — one of five options:
   - 1: General population (no known health conditions)
   - 2: Respiratory condition (asthma, COPD, or similar)
   - 3: Cardiovascular condition (heart disease, hypertension)
   - 4: Sensitive population (age 65+, or child under 13)
   - 5: Multiple conditions or heightened sensitivity

3. **Planned outdoor activity** — one of five levels:
   - 1: Brief errand (under 15 minutes outdoors)
   - 2: Light activity — walking, yard work (15–60 min)
   - 3: Moderate activity — jogging, cycling (1–2 hours)
   - 4: Vigorous exercise — running, sports (2+ hours)
   - 5: Extended outdoor work (half day or more)

---

## Step 2 — Geocoding

**Module:** `src/geocoder.py`

The location string is resolved to a latitude/longitude coordinate pair.

**Strategy (in order):**

1. If the input is a 5-digit number, look it up in the local `DFW_ZIPS` dictionary
   (~35 common DFW ZIP codes). If found, return instantly with no network call.

2. If the input looks like a city name (no digits, no commas after stripping `, TX`),
   look it up in the local `DFW_CITIES` dictionary (~50 DFW cities). If found,
   return instantly with no network call.

3. If neither dictionary matches, call the Nominatim geocoding service (OpenStreetMap)
   via the geopy library. Nominatim is queried with three progressively looser
   attempts:
   - Attempt 1: query + DFW bounding-box viewbox, `bounded=True`
   - Attempt 2: query + DFW viewbox, `bounded=False` (prefers DFW)
   - Attempt 3: query + `, TX` (no viewbox)

4. If no result is found, raise a `ValueError` with a descriptive message.

5. If a result is found, validate that the coordinates fall within the DFW bounding box
   (32.20°N to 33.80°N, 98.10°W to 96.20°W). If outside, raise a `ValueError`.

**Output:** `(latitude, longitude, display_name)`

---

## Step 3 — AirNow AQI Retrieval

**Module:** `src/api_airnow.py`

The AirNow API is queried for current air quality observations nearest to the
geocoded coordinates.

- **Endpoint:** `https://www.airnowapi.org/aq/observation/latLong/current/`
- **Parameters:** latitude, longitude, distance (25 miles), format (JSON), API key
- **Response:** list of observations, one per pollutant
- **Selection:** the observation with the highest AQI value is selected as the
  dominant reading for the location

**Key loading order:**
1. `.env` file in the project root (via python-dotenv)
2. `st.secrets` on Streamlit Community Cloud (if `.env` is not present)
3. Demo mode if neither source provides a key (AQI 85, Moderate, PM2.5)

**Output dict keys:**
- `aqi_value` (int)
- `aqi_category` (str, EPA standard label)
- `dominant_pollutant` (str)
- `reporting_area` (str)
- `source` (str: `"AirNow (EPA)"` or demo label)
- `error_detail` (str, present only if a live call failed)

---

## Step 4 — Weather Data Retrieval

**Module:** `src/api_weather.py`

The Open-Meteo API is queried for current surface weather conditions at the
geocoded coordinates.

- **Endpoint:** Open-Meteo current-weather endpoint (no key required)
- **Parameters:** latitude, longitude, current weather variables
  (temperature in Fahrenheit, relative humidity in %)
- **Fallback:** if the call fails, default values of 70°F / 50% RH are used

**Output dict keys:**
- `temperature_f` (float, degrees Fahrenheit)
- `temperature_c` (float, degrees Celsius)
- `relative_humidity` (float, percentage)

---

## Step 5 — Heat Index Calculation

**Module:** `src/heat_index.py`

The heat index is calculated from temperature and relative humidity using the
National Weather Service Rothfusz regression equation (National Weather Service, n.d.;
Rothfusz, 1990):

```
HI = -42.379 + (2.04901523 × T) + (10.14333127 × RH)
   - (0.22475541 × T × RH) - (0.00683783 × T²)
   - (0.05481717 × RH²) + (0.00122874 × T² × RH)
   + (0.00085282 × T × RH²) - (0.00000199 × T² × RH²)
```

Where T = temperature in °F and RH = relative humidity as a percentage.

**Output:** `heat_index_f` (float, degrees Fahrenheit)

This formula is used as published by NWS and has not been modified.

---

## Step 6 — AQI Risk Classification

**Module:** `src/risk_classifier.py` → `classify_aqi_risk()`

The raw AQI value is mapped to an EPA category label and a numeric score:

| AQI Value | Category | Score |
|-----------|----------|-------|
| 0–50 | Good | 1 |
| 51–100 | Moderate | 2 |
| 101–150 | Unhealthy for Sensitive Groups | 3 |
| 151–200 | Unhealthy | 4 |
| 201–300 | Very Unhealthy | 5 |
| 301+ | Hazardous | 6 |

**Output dict keys:** `aqi_risk` (str label), `aqi_score` (int 1–6)

---

## Step 7 — Heat Risk Classification

**Module:** `src/risk_classifier.py` → `classify_heat_risk()`

The heat index value is mapped to an NWS risk category and a numeric score:

| Heat Index | Category | Score |
|-----------|----------|-------|
| Below 80°F | Low | 1 |
| 80–90°F | Caution | 2 |
| 91–103°F | Extreme Caution | 3 |
| 104–124°F | Danger | 4 |
| 125°F + | Extreme Danger | 5 |

**Output dict keys:** `heat_risk` (str label), `heat_score` (int 1–5),
`heat_description` (str)

---

## Step 8 — Environmental Compound Risk

**Module:** `src/risk_classifier.py` → `classify_compound_risk()`

The AQI score (1–6) and heat score (1–5) are passed to a project-defined lookup table
(`_base_compound_tier()`) that maps each (aqi_score, heat_score) pair to a compound
risk tier. The scores are **not** simply summed.

This is **not** an official EPA, NWS, or NOAA classification. It is a
project-defined decision rule for educational purposes.

| Compound Risk Tier | Index | Example inputs |
|---|---|---|
| Low | 0 | Good AQ (1) + Low heat (1) or Caution heat (2) |
| Moderate | 1 | Good AQ (1) + Extreme Caution heat (3); Moderate AQ (2) + Caution heat (2) |
| High | 2 | Good AQ (1) + Danger heat (4); Unhealthy for SG (3) + any heat |
| Very High | 3 | Unhealthy AQ (4) + Danger/Extreme Danger; Very Unhealthy AQ (5) + any heat |
| Extreme | 4 | Hazardous AQ (6) + any heat score |

**Output dict keys:** `env_compound_risk` (str tier label),
`env_compound_index` (int 0–4)

---

## Step 9 — Personalized Caution Level

**Module:** `src/risk_classifier.py` → `classify_personalized_caution()`

The compound index is adjusted upward based on the user's health profile and
planned activity:

- **Sensitive health profile** (profiles 2–5): add +1 to the compound index
- **Vigorous or extended activity** (levels 4–5) at Moderate or higher compound
  risk: add +1

The resulting personalized index (capped at 4) maps to the same five-tier labels:
Low, Moderate, High, Very High, Extreme.

**Output dict keys:** `personalized_caution` (str tier label),
`personalized_index` (int 0–4)

---

## Step 10 — Recommendation Text Generation

**Module:** `src/recommender.py`

The personalized index, health profile, and activity level select a recommendation
from a lookup table. The recommendation consists of:

- **Tier title** (e.g., "Caution Advised")
- **Base message** (general outdoor guidance for the risk level)
- **Health context** (tailored note for the user's health profile)
- **Activity guidance** (tailored note for the planned activity)
- **Full text** (all three combined)

**Output dict keys:** `tier_number`, `tier_title`, `base_message`,
`health_context`, `activity_guidance`, `full_text`

---

## Step 11 — Output: Terminal Report

**Module:** `src/main.py`

A formatted report is printed to the terminal, organized into sections:
- Location and timestamp
- Air quality (AQI, category, pollutant, source)
- Heat conditions (temperature, humidity, heat index, heat risk)
- Environmental Compound Risk (with explanatory label)
- Personalized Caution Level (with explanatory label)
- User profile (health profile, activity level)
- Recommendation (tier title + full text)

---

## Step 12 — Output: Streamlit Browser Interface

**Module:** `app.py`

An equivalent browser interface runs at `http://localhost:8501` (or on Streamlit
Community Cloud if deployed). It presents the same session data in a structured
layout with metrics, risk badges, and a collapsible AirNow diagnostics expander.

---

## Step 13 — Output: Text Report

**Module:** `src/report_writer.py`

A timestamped `.txt` file is saved to `outputs/`. The filename includes the
location name and timestamp (e.g., `dfw_report_Dallas_TX_20250614_143022.txt`).
The file contains the full session data in a formatted layout.

---

## Step 14 — Output: CSV Session Log

**Module:** `src/csv_logger.py`

A row is appended to `outputs/dfw_session_log.csv`. If the file does not exist,
it is created with a header row. Each row records all session fields, including
coordinates, AQI, weather, heat index, both risk levels, health profile, activity
level, and recommendation tier.

---

## Step 15 — Output: Single-Location Folium Map

**Module:** `src/map_maker.py` → `create_map()`

A Folium HTML map is saved to `maps/` with a timestamped filename. It includes:
- A color-coded marker (green / orange / red / purple / blue) based on
  Environmental Compound Risk
- A popup with nine fields: location, AQI, pollutant, temperature, humidity,
  heat index, heat risk, compound risk, and personalized caution
- A shared legend for the risk color scale

---

## Advanced Step A — DFW Batch Collection

**Module:** `src/batch_collect_dfw.py`

Reads `data/dfw_sample_locations.csv` (92 DFW locations) and runs the full
data-retrieval and classification pipeline for each location using
`health_profile=1` (general population baseline). Outputs:
`outputs/dfw_batch_environmental_risk.csv`

Run after the main workflow has been tested:
```bash
python src/batch_collect_dfw.py
```

---

## Advanced Step B — Interpolation Maps

**Module:** `src/interpolation_map.py`

Reads the batch CSV and produces three demonstration interpolation maps using
`scipy.interpolate.griddata` (linear + nearest-neighbor fill):

1. `maps/dfw_interp_heat_index.html` — heat index surface
2. `maps/dfw_interp_aqi.html` — AQI surface
3. `maps/dfw_interp_compound_risk.html` — Environmental Compound Risk surface

Each map is a self-contained HTML file with an embedded base64 PNG image overlay,
sample-location markers, a color legend, and a disclaimer that the surface is a
demonstration only and not an official EPA or NWS regulatory product.

Run after the batch collection:
```bash
python src/interpolation_map.py
```

---

## Multi-Location Log Map

**Module:** `src/map_maker.py` → `create_log_map()`  
**Runner:** `src/create_log_map.py`

Reads `outputs/dfw_session_log.csv` and plots all logged sessions on a single
Folium map, colored by Environmental Compound Risk. Saved to:
`maps/dfw_logged_locations_map.html`

```bash
python src/create_log_map.py
```

---

## References

National Weather Service, National Oceanic and Atmospheric Administration. (n.d.).
*The heat index equation*. Weather Prediction Center.
https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml

Rothfusz, L. P. (1990). *The heat index 'equation' (or, more than you ever wanted to
know about heat index)*. NWS Technical Attachment SR 90-23. National Weather Service,
Southern Region Headquarters, Fort Worth, TX.
