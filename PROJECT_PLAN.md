# DFW Environmental Health Risk Advisor
## A Python-Based Tool for Air Quality, Heat Stress, and Compound Exposure Recommendations

**Status: Phase 2 — Workflow Design (no code written yet)**

---

## 1. Problem Statement

Residents of the Dallas-Fort Worth metro area face outdoor health risks from two environmental
stressors that often occur together: poor air quality and dangerous heat. Most publicly available
tools address these hazards in isolation. A resident might check AirNow for today's AQI and a
separate weather app for temperature, but neither tool explains what the combination of both
stressors means for their specific situation — their health conditions, their planned activity,
and how long they intend to be outside.

This project addresses that gap. The DFW Environmental Health Risk Advisor is a command-line
Python program that automatically retrieves real-time air quality and weather data, calculates
the heat index, classifies individual and compound risk, and delivers a single, plain-language
recommendation that accounts for who the user is and what they plan to do outdoors.

---

## 2. Why DFW Is a Suitable Study Area

The Dallas-Fort Worth Metroplex is one of the largest urban areas in the United States by land
area and population, which makes it a meaningful and policy-relevant setting for this kind of
tool. Several environmental and geographic characteristics make DFW particularly appropriate:

**Heat.** DFW routinely records some of the highest heat index values in the continental U.S.
during summer months. The combination of high temperatures and elevated relative humidity,
especially in the eastern portions of the metro, pushes the apparent temperature well above
the ambient air temperature. Heat-related illness and death are documented public health
problems in North Texas.

**Air Quality.** The DFW area has been designated a non-attainment area for ground-level ozone
by the U.S. Environmental Protection Agency. Vehicle traffic across a sprawling road network,
industrial emissions, and regional wind patterns during stagnant summer days contribute to
ozone accumulation. Fine particulate matter (PM2.5) is also a concern during high-traffic and
wildfire smoke episodes.

**Compound Exposure.** In DFW, the worst air quality days and the worst heat days frequently
coincide. Hot, stagnant atmospheric conditions that trap ground-level ozone are the same
conditions that produce extreme heat index values. This co-occurrence makes the compound risk
problem uniquely important in this metro area.

**Sensor and Data Coverage.** The DFW metro has good coverage from both EPA-certified monitoring
stations (accessible via AirNow) and community PurpleAir sensors. The National Weather Service
maintains multiple observation stations in the region and issues regular heat advisories and
excessive heat warnings during summer months.

**Population Vulnerability.** DFW has a large and growing population of elderly residents,
children, outdoor workers, and people with pre-existing respiratory and cardiovascular
conditions — exactly the populations most at risk from combined heat and air quality stressors.

---

## 3. Main Objective

Build a modular, beginner-accessible Python command-line program that:

1. Accepts a DFW location, a user health profile, and a planned outdoor activity as input
2. Automatically retrieves current AQI and weather data from public APIs
3. Calculates the heat index using the NWS Rothfusz equation
4. Classifies air quality risk, heat risk, and compound exposure risk
5. Generates a personalized recommendation in plain language
6. Exports a structured text report and a CSV log of the session
7. In a later phase, produces a map of the user's location and optional charts

---

## 4. Target Users

- **General DFW residents** who want a quick, trustworthy "go / use caution / stay in" answer
  before heading outside
- **Parents of young children** deciding about outdoor play or sports events
- **Older adults (65+)** who are more susceptible to heat illness and respiratory effects
- **People with asthma, COPD, or chronic heart conditions** who need stricter thresholds
- **Outdoor workers** (landscapers, construction workers, utility crews) facing occupational exposure
- **Recreational athletes** who want to plan safe training times

---

## 5. User Inputs

The program collects three categories of input from the user at the start of each session.
All data retrieval and computation happen automatically after these inputs are provided.

### 5a. DFW Location
The user may enter any of the following:
- A city name within the DFW metro (e.g., Dallas, Fort Worth, Arlington, Plano, Irving)
- A ZIP code within the DFW metro (e.g., 75201, 76102, 75062)
- A street address (geocoded to coordinates for API calls)

The program will validate that the provided location falls within the DFW metro bounding box
and reject locations outside the service area with a helpful message.

### 5b. Health Profile
The user selects from a numbered menu:
1. General population — no specific health concerns
2. Respiratory condition (asthma, COPD, allergies)
3. Cardiovascular condition (heart disease, hypertension)
4. Sensitive population (age 65 or older, or child under 13)
5. Multiple conditions or heightened sensitivity

The health profile adjusts the risk thresholds and the language of the recommendation.
Users in categories 2–5 receive stricter guidance at lower risk levels.

### 5c. Planned Outdoor Activity
The user selects from a numbered menu:
1. Brief errand or short walk (under 15 minutes)
2. Light activity — leisurely walk, yard work, gardening (15–60 minutes)
3. Moderate activity — jogging, cycling, recreational sports (1–2 hours)
4. Vigorous exercise — running, competitive sports, intense training (2+ hours)
5. Extended outdoor work — occupational or prolonged exposure (half-day or more)

Activity level affects both the recommendation language and the compound risk severity,
because more intense breathing during exercise increases pollutant intake.

---

## 6. Data Retrieved Automatically

Once the user provides their three inputs, the program performs all data retrieval
without further prompting.

### 6a. Air Quality Data
- **Source:** AirNow API (EPA)
- **Data retrieved:** Current AQI value, dominant pollutant, AQI category
- **Query method:** By ZIP code or by latitude/longitude derived from geocoding
- **Update frequency:** Hourly from EPA-certified monitors

### 6b. Temperature
- **Source:** Open-Meteo API (primary) or NWS API (alternate)
- **Data retrieved:** Current air temperature in degrees Celsius, converted to Fahrenheit
  for the heat index calculation
- **Units used internally:** Degrees Fahrenheit (required by the Rothfusz equation)

### 6c. Relative Humidity
- **Source:** Open-Meteo API (primary) or NWS API (alternate)
- **Data retrieved:** Current relative humidity as a percentage (e.g., 68, not 0.68)
- **Units used internally:** Percentage (required by the Rothfusz equation)

---

## 7. APIs to Use

### Recommended API for Air Quality: AirNow (EPA)

**Why AirNow:**
AirNow is the official U.S. government air quality data platform operated by the EPA. It
provides AQI values calculated directly from EPA-certified monitoring stations, which means
the values follow the exact same scale that official health advisories use. For a Python
class project, AirNow is ideal for three reasons:

1. It requires a simple, free API key obtained by registering at airnowapi.org — one key,
   immediate access, no billing setup.
2. The API response is clean JSON or CSV with straightforward fields: AQI value, category
   name, and pollutant. There is very little data wrangling needed.
3. The query is simple: send a ZIP code (or lat/lon) and a date, receive a short response.
   This is an excellent introduction to working with web APIs in Python using the `requests`
   library.

**Endpoint to use:**
`https://www.airnowapi.org/aq/observation/zipCode/current/`
Parameters: `zipCode`, `format=application/json`, `API_KEY`

**Beginner note:** AirNow data updates once per hour. If the API returns no data for a
given ZIP code, the program should attempt the nearest monitoring station by lat/lon.

---

### Recommended API for Weather/Heat Data: Open-Meteo

**Why Open-Meteo:**
Open-Meteo is an open-source weather API that requires no API key for basic use. This makes
it the most beginner-friendly option for a Python class project:

1. No registration, no key, no account — the student can make a working API call in minutes.
2. The request format is clean: pass latitude and longitude as URL parameters, specify the
   variables you want (temperature_2m, relativehumidity_2m), and receive a JSON response.
3. Temperature is returned in Celsius by default (easily converted to Fahrenheit), and
   relative humidity is returned as a percentage — exactly the two values needed for the
   Rothfusz heat index equation.
4. It is reliable, well-documented, and used widely in academic and hobbyist projects.

**Endpoint to use:**
`https://api.open-meteo.com/v1/forecast`
Parameters: `latitude`, `longitude`, `current_weather=true`,
`hourly=relativehumidity_2m,temperature_2m`, `temperature_unit=fahrenheit`

**Alternate: NWS API** — if the instructor or project rubric requires a .gov data source,
the NWS API at `api.weather.gov` can provide the same data. It requires no API key but
does require a User-Agent header. It is somewhat more complex to navigate than Open-Meteo
because it uses a two-step lookup (first get the grid point, then get observations), so
it is recommended as the advanced-version option.

---

## 8. Heat Index Calculation Method

The program uses the **National Weather Service Rothfusz Regression Equation** to calculate
the heat index. This is the only heat index formula used in this project.

### Inputs Required
- **T** = air temperature in degrees **Fahrenheit** (converted from Celsius: F = C × 9/5 + 32)
- **RH** = relative humidity as a **percentage** (e.g., enter 65, not 0.65)

### Rothfusz Equation — Used for All Temperatures in This Project

```
HI = -42.379 + (2.04901523*T) + (10.14333127*RH) - (.22475541*T*RH)
     - (.00683783*T*T) - (.05481717*RH*RH) + (.00122874*T*T*RH)
     + (.00085282*T*RH*RH) - (.00000199*T*T*RH*RH)
```

Where:
- T = air temperature in degrees Fahrenheit
- RH = relative humidity as a percentage (e.g., 65)
- HI = heat index in degrees Fahrenheit

### Temperature Note

This formula is most meaningful for warm and humid conditions (generally T ≥ 80°F,
RH ≥ 40%). This project focuses on heat-risk situations in the DFW area, where summer
temperatures frequently meet or exceed these conditions. The formula is applied for all
temperatures in this version; a code comment will note that results below 80°F carry
limited practical meaning for heat risk assessment.

The Steadman simplified formula and NWS adjustment factors are not used in this version.

### Why This Matters for DFW

During peak summer months, DFW temperatures routinely exceed 95°F with relative humidity
between 40% and 70%. These values put the heat index firmly in the "Extreme Caution" to
"Danger" range, making this calculation essential and non-trivial for this geographic setting.

---

## 9. Air Quality Classification

The program uses the **EPA/AirNow official AQI categories** to classify air quality risk.
These are applied directly to the AQI value returned by the AirNow API.

| AQI Value   | Category                        | Color Label | Health Implication                              |
|-------------|----------------------------------|-------------|--------------------------------------------------|
| 0 – 50      | Good                            | Green       | No meaningful risk; outdoor activities fine.    |
| 51 – 100    | Moderate                        | Yellow      | Acceptable for most; unusually sensitive people may notice effects. |
| 101 – 150   | Unhealthy for Sensitive Groups  | Orange      | General public unaffected; sensitive groups should limit prolonged outdoor exertion. |
| 151 – 200   | Unhealthy                       | Red         | Everyone may experience effects; sensitive groups should avoid prolonged outdoor activity. |
| 201 – 300   | Very Unhealthy                  | Purple      | Health alert; everyone should avoid prolonged outdoor exertion. |
| 301 – 500   | Hazardous                       | Maroon      | Emergency conditions; avoid all outdoor activity. |

**Sensitive group adjustment:** Users who entered health profile 2, 3, 4, or 5 are treated
as one risk tier higher than the table above for the purposes of recommendation language.
For example, an AQI of 120 (Orange) triggers a "High" air quality warning for a user with
asthma, whereas a general-population user would receive a "Moderate" warning.

---

## 10. Heat Risk Classification

The program uses the **NWS heat index guidance** to classify heat risk based on the
calculated heat index value.

| Heat Index (°F) | Risk Category   | Color Label   | Possible Health Effects                              |
|-----------------|-----------------|---------------|-------------------------------------------------------|
| Below 80        | Low             | Blue/None     | No significant heat-related stress expected.          |
| 80 – 90         | Caution         | Yellow        | Fatigue possible with prolonged exposure and activity.|
| 91 – 103        | Extreme Caution | Orange        | Heat cramps and heat exhaustion possible.             |
| 104 – 124       | Danger          | Red           | Heat cramps/exhaustion likely; heatstroke possible.   |
| 125 and above   | Extreme Danger  | Maroon        | Heatstroke highly likely with any continued exposure. |

**Sensitive group adjustment:** Users in health profile categories 2–5 (respiratory,
cardiovascular, elderly/child, multiple conditions) are treated as one tier higher
than the standard table above. For example, a heat index of 95°F puts a healthy adult
in "Extreme Caution," but the same heat index puts an elderly user with heart disease
in the "Danger" tier for recommendation purposes.

---

## 11. Compound Risk Decision Rule

The compound risk tier represents the overall environmental health risk when both air
quality and heat stress are considered together. This is the central original contribution
of this project compared to tools that evaluate each factor alone.

**Core principle:** When both air quality and heat independently exceed low-risk thresholds
on the same day, the combined physiological burden is greater than either factor alone.
Breathing requires more effort during heat stress, which increases pollutant intake per
breath. The compound rule captures this interaction.

### Compound Risk Matrix (General Population)

| Air Quality Risk    | Heat Risk             | Compound Risk Tier         |
|---------------------|-----------------------|----------------------------|
| Good                | Low                   | **Low**                    |
| Good                | Caution               | **Low**                    |
| Good                | Extreme Caution       | **Moderate**               |
| Good                | Danger or higher      | **High**                   |
| Moderate            | Low                   | **Low**                    |
| Moderate            | Caution               | **Moderate**               |
| Moderate            | Extreme Caution       | **Moderate**               |
| Moderate            | Danger or higher      | **High**                   |
| USG (Orange)        | Low or Caution        | **Moderate**               |
| USG (Orange)        | Extreme Caution       | **High**                   |
| USG (Orange)        | Danger or higher      | **High**                   |
| Unhealthy (Red)     | Any                   | **High**                   |
| Unhealthy (Red)     | Danger or higher      | **Very High**              |
| Very Unhealthy      | Any                   | **Very High**              |
| Hazardous           | Any                   | **Extreme**                |

*USG = Unhealthy for Sensitive Groups*

### Named Risk Tiers and What They Mean

| Tier        | Meaning                                                                 |
|-------------|-------------------------------------------------------------------------|
| Low         | Air quality concern only, heat concern only, or both are minimal.       |
| Moderate    | One factor is elevated or both are mildly elevated; caution advised.    |
| High        | At least one factor is significantly elevated; sensitive groups at risk; general public should limit time outdoors. |
| Very High   | Multiple factors are severely elevated; all groups should reduce outdoor exposure significantly. |
| Extreme     | Emergency-level conditions; avoid all non-essential outdoor exposure.   |

**Sensitive group override:** For users in health profile categories 2–5, the compound
tier is automatically elevated one level above the table above (capped at Extreme).

---

## 12. Personalized Recommendation Logic

The final recommendation combines four inputs: AQI category, heat risk, health profile,
and planned outdoor activity. The output is a plain-language statement with specific
actionable guidance — not a generic warning.

### Logic Flow

```
compound_tier + health_profile + activity_level
          |
          v
   recommendation_tier (1–5 scale)
          |
          v
   message template selected
          |
          v
   customized with activity name and health group label
          |
          v
   printed to terminal + saved to report
```

### Recommendation Tiers

**Tier 1 — Proceed (Low compound risk, any health profile, any activity):**
Conditions are safe. Proceed with your planned activity. No special precautions needed.

**Tier 2 — Proceed with Awareness (Moderate compound risk, general population, light/brief activity):**
Conditions are acceptable for most people. Stay hydrated. Monitor how you feel.
If you have a health condition, consider the Tier 3 guidance instead.

**Tier 3 — Use Caution (Moderate compound risk + sensitive group, OR High compound risk + general population + brief activity):**
Conditions are elevated. Shorten your planned activity. Avoid peak hours (10 AM – 4 PM).
Take water and shade breaks. People with respiratory or heart conditions should consider
moving their activity indoors or postponing.

**Tier 4 — Limit Outdoor Time (High compound risk, general population, moderate/vigorous activity; OR High + sensitive group, any activity):**
Outdoor conditions pose meaningful health risk today. Limit outdoor time to under 20
minutes if necessary. Reschedule vigorous activity for early morning or after sunset.
Sensitive groups should remain indoors during peak hours.

**Tier 5 — Avoid Outdoors (Very High or Extreme compound risk, any profile; OR High compound risk + sensitive group + vigorous/extended activity):**
Conditions are dangerous. Avoid non-essential outdoor exposure. If you must go outside,
limit it to a few minutes and return to air-conditioned space immediately. Seek emergency
care if you experience chest pain, difficulty breathing, or signs of heat exhaustion.

### Activity-Specific Additions
After the tier recommendation, the program appends one or two sentences tailored to the
specific activity the user entered. For example:
- Running → "If you must run, move your workout indoors or run before 7 AM."
- Yard work → "Yard work in these conditions is best done in early morning or after sunset
  with frequent water breaks."
- Walking a child → "Children are especially sensitive; keep this outing brief and stay in
  shaded areas."

---

## 13. Expected Outputs

### 13a. Terminal Display (every session)
A formatted summary printed to the console showing:
- Location and timestamp
- Raw AQI value and AQI category
- Temperature (°F), relative humidity (%), and calculated heat index (°F)
- Air quality risk tier, heat risk tier, compound risk tier
- Personalized recommendation (tier label + full text)

### 13b. Personalized Environmental Health Report (outputs/ folder)
A plain-text or Markdown file saved to `outputs/` with a timestamped filename
(e.g., `report_dallas_20260614_143022.txt`). Contents:
- All terminal display data in structured format
- Full recommendation text
- Raw API values (for reference and reproducibility)
- Disclaimer language (see Section 16)

### 13c. CSV Result Log (outputs/ folder)
A single cumulative CSV file (`outputs/dfw_session_log.csv`) that appends one row per
program run. Columns:

| Column              | Description                                      |
|---------------------|--------------------------------------------------|
| timestamp           | Date and time of the session                     |
| location_input      | What the user typed                              |
| latitude            | Geocoded latitude                                |
| longitude           | Geocoded longitude                               |
| aqi_value           | Raw AQI from AirNow                             |
| aqi_category        | EPA category label                               |
| dominant_pollutant  | Reported by AirNow                              |
| temperature_f       | Current air temperature in °F                   |
| relative_humidity   | Current RH in %                                 |
| heat_index_f        | Calculated heat index in °F                     |
| air_quality_risk    | Classified air quality risk tier                 |
| heat_risk           | Classified heat risk tier                        |
| compound_risk       | Compound exposure tier                           |
| health_profile      | User-selected health profile (1–5)              |
| activity_level      | User-selected activity level (1–5)              |
| recommendation_tier | Final recommendation tier (1–5)                 |

### 13d. Location Map (maps/ folder) — Phase 6
An interactive HTML map (using Folium) saved to `maps/` showing:
- A marker at the user's location
- A color-coded label indicating today's compound risk tier
- Optionally, nearby AirNow monitoring stations as reference points

### 13e. Advanced Map — AQ and Heat Overlap (maps/ folder) — Phase 6
A map showing both AQI and heat index surface values across DFW, with the user's
location marked. This requires fetching data across multiple DFW ZIP codes or grid
points and is planned as an advanced/extra-credit feature.

### 13f. Charts (charts/ folder) — Phase 6 (optional)
- Bar chart comparing today's AQI and heat index to the DFW seasonal average
- Risk tier distribution chart if multiple sessions have been logged to CSV

---

## 14. Suggested Python File/Module Structure (src/ folder)

```
src/
├── main.py                  Entry point; orchestrates all modules
├── user_input.py            Collects and validates location, health profile, activity
├── geocoder.py              Converts city/ZIP/address to latitude and longitude
├── api_airnow.py            Calls AirNow API; returns AQI value, category, pollutant
├── api_weather.py           Calls Open-Meteo (or NWS); returns temperature and RH
├── heat_index.py            Implements Rothfusz equation and NWS adjustments
├── risk_classifier.py       Applies AQI category, heat risk, compound risk logic
├── recommender.py           Selects recommendation tier and builds message text
├── report_writer.py         Writes the text report to outputs/
├── csv_logger.py            Appends session data row to the CSV log
└── map_maker.py             (Phase 6) Generates Folium maps; saves to maps/
```

**Module interaction flow:**

```
main.py
  |
  ├── user_input.py  ──>  geocoder.py
  |                            |
  |                     (lat, lon, location_name)
  |                            |
  ├── api_airnow.py  <─────────┤
  ├── api_weather.py <─────────┘
  |
  ├── heat_index.py      (uses temperature + RH from api_weather)
  ├── risk_classifier.py (uses AQI + heat_index + health_profile)
  ├── recommender.py     (uses compound_risk + activity_level + health_profile)
  |
  ├── report_writer.py   (writes outputs/ text file)
  ├── csv_logger.py      (appends to outputs/ CSV)
  └── map_maker.py       (Phase 6, writes maps/ HTML)
```

---

## 15. Beginner Version vs. Advanced Version

### Beginner Version (Phase 2–5 deliverable)

| Feature                         | Approach                                                    |
|---------------------------------|-------------------------------------------------------------|
| Location input                  | City name or ZIP code only                                  |
| Geocoding                       | Use `geopy` Nominatim or hardcode DFW city coordinates      |
| Air quality API                 | AirNow by ZIP code — simplest endpoint                      |
| Weather API                     | Open-Meteo — no key required, simple JSON response          |
| Heat index                      | Rothfusz equation in a single function                      |
| Risk classification             | Lookup tables using if/elif chains                          |
| Recommendation                  | Five pre-written tier templates, filled in with user values |
| Report                          | Plain .txt file written with open() and write()             |
| CSV logging                     | Appended with Python csv module                             |
| Error handling                  | Basic try/except around API calls; default message if fails |
| Maps and charts                 | Not included                                                |

### Advanced Version (Phase 6+ / extra credit)

| Feature                         | Approach                                                    |
|---------------------------------|-------------------------------------------------------------|
| Location input                  | Full street address geocoding with geopy                    |
| Air quality                     | AirNow + optional PurpleAir fallback for dense coverage     |
| Weather source                  | NWS two-step API (grid point → observation)                 |
| Heat index                      | Full NWS logic including both adjustment conditions         |
| Risk classification             | Dictionary-based with sensitive-group modifier              |
| Recommendation                  | Activity-specific appended sentences per tier               |
| Location map                    | Folium interactive HTML map with compound risk marker       |
| Multi-location map              | AQI and heat surface across DFW ZIP codes (Phase 6)        |
| Charts                          | matplotlib bar/line charts from accumulated CSV log data    |
| Error handling                  | Retry logic, fallback API switching, missing-data imputation|

---

## 16. Limitations and Ethical / Public Health Cautions

### Data Limitations
- **AirNow monitors are sparse in some DFW suburbs.** If the nearest EPA monitor is
  several miles away, the AQI value may not reflect hyper-local conditions (e.g., near
  a highway, industrial facility, or construction site).
- **Open-Meteo provides model-based weather data**, not direct station observations.
  Values may differ slightly from the NWS weather station nearest the user's location.
- **The heat index equation has a defined applicability range.** The Rothfusz equation
  is designed for temperatures at or above 80°F and is less meaningful at lower temperatures.
  The program will return the actual air temperature in place of a computed heat index
  when conditions fall outside this range.
- **Data updates are not real-time.** AirNow data refreshes hourly. A sudden change
  in conditions (e.g., wind shift, approaching thunderstorm, industrial incident) will
  not be reflected until the next update cycle.

### Health and Ethical Cautions
- **This tool does not provide medical advice.** Recommendations are based on publicly
  available EPA and NWS guidance frameworks. Users with serious health conditions should
  consult their physician about outdoor activity limits.
- **The compound risk rule is a simplified model.** It is designed to be conservative
  and accessible, not clinically validated. Real-world compound exposure effects depend on
  individual physiology, medication use, acclimatization status, and many other factors
  not captured here.
- **The program should not be used to override professional emergency guidance.** If NWS
  has issued an Excessive Heat Warning, Air Quality Action Day, or health emergency alert
  for the DFW area, those official advisories take precedence over this tool's output.
- **Location data entered by the user is used only locally.** This project does not
  transmit, store, or share user location or health profile information externally.
  All processing happens on the local machine.

---

## 17. How This Project Differs from the Phoenix Sample

| Dimension             | Phoenix Reference Project                        | This DFW Project                                              |
|-----------------------|--------------------------------------------------|---------------------------------------------------------------|
| Study area            | Phoenix, Arizona metro                           | Dallas-Fort Worth, Texas metro                                |
| Environmental factors | Air quality only (PM2.5 via PurpleAir)           | Air quality + heat stress (compound risk)                     |
| Heat analysis         | Not included                                     | Heat index via NWS Rothfusz equation; heat risk classification|
| Compound risk         | Not applicable                                   | Central feature: combined AQ + heat decision rule            |
| Primary AQ source     | PurpleAir (community sensors, PM2.5 focus)       | AirNow (EPA-certified, AQI-based, ozone + PM2.5)             |
| Weather data          | Retrieved from PurpleAir sensor fields           | Dedicated weather API (Open-Meteo or NWS)                    |
| Spatial analysis      | Inverse Distance Weighting across 70+ sensors    | Single-location lookup; multi-location map in advanced phase  |
| Local address DB      | 668,000+ Phoenix addresses loaded from CSV       | Geocoding via geopy or hardcoded DFW city centroids          |
| Format                | Jupyter Notebook (.ipynb)                        | Modular Python scripts (.py files) in src/ folder            |
| Visualization         | Interactive Folium maps + matplotlib trends      | Planned for Phase 6; not in core beginner deliverable        |
| Beginner accessibility| Intermediate-to-advanced (IDW, scipy, base64)    | Tiered: beginner core + optional advanced features           |
| Health profile        | 5-level sensitivity scale                        | 5-level sensitivity scale with compound risk modifier        |
| Activity              | 5-level intensity scale with duration            | 5-level intensity scale; duration folded into activity type  |
| CSV logging           | Not a primary output                             | Core deliverable; cumulative session log                      |
| Pollutant focus       | PM2.5 only                                       | All AQI-relevant pollutants (ozone dominant in DFW summer)   |

The fundamental difference is that this project treats **two simultaneous environmental
stressors** as its core problem, whereas the Phoenix reference treats air quality alone.
The compound risk classification system is the original analytical contribution of this
project and does not exist in the reference material.

---

## Development Phase Checklist

- [x] Phase 1: Project setup, folder structure, planning files
- [x] Phase 2: Workflow design (this document)
- [ ] Phase 3: Obtain API keys (AirNow); confirm Open-Meteo access
- [ ] Phase 4: Write and test individual modules (user_input, geocoder, api_airnow, api_weather)
- [ ] Phase 5: Write heat_index.py and risk_classifier.py; validate with known DFW scenarios
- [ ] Phase 6: Write recommender.py, report_writer.py, csv_logger.py
- [ ] Phase 7: Write map_maker.py and optional charts (advanced)
- [ ] Phase 8: Integrate all modules in main.py; end-to-end testing
- [ ] Phase 9: Final cleanup, comments, and submission

---

## Key Design Principles

- **No hardcoded environmental values:** All AQI and weather data come from live API calls
- **Modular:** Each concern (input, retrieval, calculation, classification, output) lives
  in its own file; modules can be tested independently
- **Tiered complexity:** The beginner version works without maps or advanced geocoding;
  the advanced version extends naturally from the same codebase
- **Readable output:** A non-technical DFW resident should understand the recommendation
  without knowing what an AQI or heat index is
- **Reproducible:** Every session is logged to CSV; results can be reviewed and compared
- **Ethically framed:** The tool supplements, not replaces, official health guidance
