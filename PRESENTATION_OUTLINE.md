# Presentation Outline
## DFW Environmental Health Risk Advisor

---

### Slide 1 — Title

- **Title:** DFW Environmental Health Risk Advisor: A Python-Based Tool for Air Quality,
  Heat Stress, and Compound Exposure Recommendations
- **Course / Semester**
- **Author name and date**
- One-sentence summary: "A Python tool that retrieves real-time EPA air quality and
  weather data, calculates the heat index, and provides personalized outdoor health
  recommendations for Dallas–Fort Worth residents."

---

### Slide 2 — Problem

Key points:
- Metro-area air quality alerts and heat advisories are typically broadcast for large
  regions, not specific neighborhoods or streets
- They do not combine air quality and heat risk into a single, actionable number
- They do not adjust for individual health conditions or planned activity level
- A person with asthma planning a two-hour run needs more specific guidance than a
  healthy adult running a quick errand

Motivating question: *How can we give DFW residents a location-specific, health-informed
compound risk assessment that integrates both air quality and heat stress?*

---

### Slide 3 — Study Area

Key points:
- Dallas–Fort Worth Consolidated Metropolitan Statistical Area
- One of the largest metro areas in the U.S. — 9,000+ square miles
- Spans Dallas, Tarrant, Collin, Denton, Rockwall, Ellis, Kaufman, Parker, Johnson,
  and Wise counties
- Extreme summer heat — frequently exceeds 100°F
- Air quality concerns: ground-level ozone, PM2.5
- Diverse communities: urban, suburban, rural; large outdoor-worker population;
  large elderly population

Optional: include a simple map of the DFW bounding box and the 92 sample locations
used in the batch analysis.

---

### Slide 4 — Data Sources

| Source | What It Provides | Key Required? |
|--------|-----------------|---------------|
| EPA AirNow API | Real-time AQI, category, pollutant | Yes (free) |
| Open-Meteo API | Temperature (°F), relative humidity (%) | No |
| Nominatim / geopy | Geocoding: city, ZIP, address, landmark | No |
| User input | Health profile, planned activity | N/A |

- Cite EPA AirNow (https://docs.airnowapi.org/) and Open-Meteo (https://open-meteo.com/)
- Note that AirNow uses the nearest monitoring station within 25 miles

---

### Slide 5 — Methods / Workflow

Present the workflow as a diagram or numbered list:

```
User input → Geocoding → AirNow AQI → Open-Meteo weather
  → Heat index (NWS Rothfusz equation)
    → AQI classification (EPA categories)
    → Heat risk classification (NWS thresholds)
      → Environmental Compound Risk (project-defined: AQI score and heat score via lookup table)
        → Personalized Caution Level (adjusted for health + activity)
          → Recommendation text
            → Terminal / Streamlit / report / CSV / map
```

Note: Environmental Compound Risk is a project-defined decision rule, not an official
EPA, NWS, NOAA, or CDC regulatory index.

Heat index formula: NWS Rothfusz regression equation (National Weather Service, n.d.;
Rothfusz, 1990):

```
HI = -42.379 + (2.04901523 × T) + (10.14333127 × RH) - ...
```

---

### Slide 6 — User Interaction

Key points:
- The user can enter their location as a city, ZIP code, full street address, or landmark
  (e.g., "University of Texas at Dallas")
- The user selects a health profile (5 options) and planned outdoor activity (5 levels)
- The terminal version runs interactively with printed prompts
- The Streamlit app presents the same inputs as dropdown menus in a browser
- Both interfaces produce identical results

Show screenshots or a side-by-side comparison of terminal vs. Streamlit output if
available.

---

### Slide 7 — Core Results

Key points:
- The tool produces two risk outputs per session:
  - **Environmental Compound Risk:** based only on AQI and heat index; not personalized
  - **Personalized Caution Level:** adjusted upward for sensitive health profiles and
    high-intensity activity
- AQI categories follow EPA standard (U.S. EPA, n.d.)
- Heat risk thresholds follow NWS guidance (National Weather Service, n.d.)
- Each tier maps to a specific recommendation: tier title, health note, activity guidance

Example: present one or two sample sessions with inputs and outputs to illustrate the
tool's behavior for different profiles (e.g., general population vs. asthma patient).

---

### Slide 8 — Maps and Interpolation Outputs

Key points:
- Single-session Folium maps: color-coded marker (green/orange/red/purple) by compound
  risk; popup with nine data fields; legend
- Multi-session log map: all recorded sessions on one map
- DFW batch collection: 92 sampled locations across the metro (10 counties)
- Three demonstration interpolation maps generated from the batch data:
  - Heat index surface
  - AQI surface
  - Environmental Compound Risk surface
- Interpolation uses `scipy.interpolate.griddata` (linear + nearest-neighbor fill)
- Maps are embedded as self-contained HTML files with base64 PNG overlays

**Important:** interpolation maps are demonstration surfaces from sampled locations.
They are not official EPA or NWS regulatory products.

---

### Slide 9 — Limitations

- AirNow data come from the nearest monitoring station (within 25 miles) and may not
  reflect street-level or neighborhood-level exposure
- Open-Meteo weather estimates may not capture localized microclimates
- Nominatim geocoding accuracy varies; it is not survey-grade
- Interpolated maps are visual demonstrations, not regulatory products
- Environmental Compound Risk is a project-defined educational rule, not a validated
  epidemiological index
- This tool does not provide medical advice or clinical recommendations

---

### Slide 10 — Future Work

- Integrate PurpleAir sensor data for finer spatial resolution
- Apply official DFW county shapefiles for boundary clipping
- Add time-series trend visualization (AQI and heat over a day or week)
- Expand ZIP-level coverage across all DFW communities
- Add uncertainty notation to interpolated surfaces
- Deploy publicly on Streamlit Community Cloud
- Improve mobile accessibility and layout
- Add multilingual output (Spanish) for DFW's Spanish-speaking population

---

### Slide 11 — Conclusion

- This tool demonstrates a full Python data-science pipeline: API retrieval, geocoding,
  scientific calculation, risk classification, and multiple output formats
- The compound risk model combines two officially recognized environmental health stressors
  (air quality and heat) into a single, user-readable risk tier
- Personalized adjustments for health profile and activity level make the recommendation
  more actionable than a broadcast advisory
- The project illustrates how open government data (EPA AirNow) and open APIs
  (Open-Meteo, Nominatim) can be combined to build public health support tools
- All classification thresholds are derived from authoritative sources (EPA, NWS/NOAA)
  and have not been modified

---

## References for Presentation

National Weather Service, National Oceanic and Atmospheric Administration. (n.d.).
*The heat index equation*. https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml

National Weather Service, National Oceanic and Atmospheric Administration. (n.d.).
*Heat index*. https://www.weather.gov/safety/heat-index

Rothfusz, L. P. (1990). *The heat index 'equation'*. NWS Technical Attachment SR 90-23.

U.S. Environmental Protection Agency. (n.d.). *AQI basics*. AirNow.
https://www.airnow.gov/aqi/aqi-basics/

U.S. Environmental Protection Agency. (n.d.). *AirNow API*. https://docs.airnowapi.org/

Open-Meteo. (n.d.). *Open-Meteo weather API*. https://open-meteo.com/en/docs
