# DFW Environmental Health Risk Advisor

A Python tool that retrieves real-time EPA air quality and weather data for any
Dallas–Fort Worth location and delivers a personalized outdoor health recommendation
based on your health profile and planned activity. Available as both a terminal program
and a Streamlit browser interface.

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

Required libraries: `requests`, `python-dotenv`, `geopy`, `pandas`, `folium`,
`numpy`, `scipy`, `matplotlib`, `pillow`, `streamlit`.

### 2. Set your AirNow API key

The AirNow API (EPA) requires a free key. Open-Meteo and Nominatim do not require
a key.

> **No key yet?** The program runs without a key using demo AQI data (AQI 85,
> Moderate, PM2.5). All other features — weather retrieval, heat index, risk
> classification, recommendation, report, CSV log, and maps — work normally in demo
> mode. Real-time air quality data requires a free AirNow API key.

**Step 1** — Register for a free key at: https://docs.airnowapi.org/

**Step 2** — Copy `.env.example` to a new file named `.env` in the project root:

```
.env.example  →  copy to  →  .env
```

**Step 3** — Open `.env` and replace the placeholder with your actual key:

```
AIRNOW_API_KEY=your_actual_key_here
```

**Step 4** — Do not share or commit `.env`. It contains your personal API key.
The included `.gitignore` already excludes `.env` and `.streamlit/secrets.toml`.

---

## Running the Application

### Terminal version

```bash
python src/main.py
```

The program prompts for a DFW location, health profile (1–5), and planned outdoor
activity (1–5), then retrieves live data and prints your personalized recommendation.

You can enter your location as a **city name**, **ZIP code**, **street address**,
or **landmark**:

| Format | Example |
|--------|---------|
| City name | `Dallas` or `Richardson, TX` |
| ZIP code | `75080` |
| Street address | `800 W Campbell Rd, Richardson, TX` |
| Landmark | `University of Texas at Dallas` |

### Streamlit browser interface

```bash
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`). The browser
interface uses the same `.env` key as the terminal version — no extra setup needed.

### Multi-location log map

After running several sessions, generate a map of all logged locations:

```bash
python src/create_log_map.py
```

Output: `maps/dfw_logged_locations_map.html` — open in any browser.

### DFW batch collection (advanced)

Collect environmental risk data for 92 sampled DFW locations:

```bash
python src/batch_collect_dfw.py
```

This reads `data/dfw_sample_locations.csv`, calls AirNow and Open-Meteo for each
location, and saves the results to `outputs/dfw_batch_environmental_risk.csv`.
Run this before generating interpolation maps.

> **Note:** This script makes up to 92 AirNow API calls. In demo mode (no key),
> it runs immediately without rate limiting. With a live key, it pauses between
> calls to stay within AirNow's usage guidelines.

### Interpolation maps (advanced)

Generate three demonstration spatial interpolation maps from the batch data:

```bash
python src/interpolation_map.py
```

Run `batch_collect_dfw.py` first. This produces:

| Map file | What it shows |
|----------|--------------|
| `maps/dfw_interp_heat_index.html` | Interpolated heat index surface |
| `maps/dfw_interp_aqi.html` | Interpolated AQI surface |
| `maps/dfw_interp_compound_risk.html` | Interpolated compound risk surface |

These maps are **demonstration surfaces** from sampled locations. They are not
official EPA or NWS regulatory products.

---

## Deploying to Streamlit Community Cloud

Streamlit Community Cloud is a free hosting service for Streamlit apps.

**Before pushing to GitHub — protect your API key:**

1. Confirm `.env` is listed in `.gitignore` (it is by default in this project).
2. Never add `.env` to a Git commit. Your key must stay out of version control.
3. Do not commit `.streamlit/secrets.toml` either — it is also in `.gitignore`.

**Deploy steps:**

1. Push your project to a GitHub repository (public or private).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app** → select your repository → set the main file to `app.py`.
4. Click **Advanced settings** → open the **Secrets** tab.
5. Paste the following, replacing the placeholder with your real key:

```toml
AIRNOW_API_KEY = "your_actual_key_here"
```

6. Click **Save** → **Deploy**.

The app reads `AIRNOW_API_KEY` from Streamlit secrets automatically on Community
Cloud. Your local `.env` file is never uploaded — only the code is deployed.

---

## Project Structure

```
dfw_environmental_health_advisor/
├── .env                          Your API key (create from .env.example — do not commit)
├── .env.example                  Template showing required environment variables
├── .gitignore                    Excludes .env and Streamlit secrets from Git
├── .streamlit/
│   └── secrets.toml.example      Streamlit secrets format reference
├── app.py                        Streamlit browser interface
├── requirements.txt              Python package dependencies
├── README.md                     This file
├── FINAL_PROJECT_SUMMARY.md      Complete project description and citations
├── PROJECT_WORKFLOW.md           Step-by-step workflow documentation
├── PRESENTATION_OUTLINE.md       Slide-by-slide presentation guide
├── REFERENCES.md                 All sources cited in the project
├── TESTING_SUMMARY.md            Test scenarios and heat boundary check results
├── DATA_SOURCES_AND_CLASSIFICATIONS.md  AQI scales, heat index equation, API notes
├── PROJECT_IDEA_NOTES.md         Project concept and scope
├── PROJECT_PLAN.md               Development phases and module map
├── src/
│   ├── main.py                   Entry point — terminal version
│   ├── user_input.py             Collects location, health profile, activity
│   ├── geocoder.py               City/ZIP/address/landmark → coordinates
│   ├── api_airnow.py             AirNow API — key from .env or Streamlit secrets
│   ├── api_weather.py            Open-Meteo API (no key required)
│   ├── heat_index.py             NWS Rothfusz heat index calculation
│   ├── risk_classifier.py        AQI, heat, compound, and personalized risk logic
│   ├── recommender.py            Personalized recommendation text
│   ├── report_writer.py          Saves text report to outputs/
│   ├── csv_logger.py             Appends session row to CSV log
│   ├── map_maker.py              Single-session and log Folium maps
│   ├── create_log_map.py         Standalone runner for the multi-location log map
│   ├── batch_collect_dfw.py      Batch data collection for 92 DFW locations
│   └── interpolation_map.py      Generates three DFW interpolation maps
├── data/
│   └── dfw_sample_locations.csv  92 DFW sample locations (lat/lon, county)
├── notebooks/
│   ├── 01_project_workflow_demo.ipynb
│   ├── 02_heat_index_and_risk_classification_demo.ipynb
│   ├── 03_api_data_retrieval_demo.ipynb
│   └── 04_final_project_demo.ipynb
├── outputs/                      Text reports and CSV log (created at runtime)
├── maps/                         Folium HTML maps (created at runtime)
├── charts/                       Charts (planned)
└── reference_sample_do_not_copy/ Reference material — workflow style only
```

---

## Features

- Real-time AQI retrieval via EPA AirNow API
- Real-time temperature and humidity via Open-Meteo API (no key needed)
- Heat index calculation using the NWS Rothfusz regression equation
- AQI risk classification following EPA standard categories
- Heat risk classification following NWS heat index thresholds
- Environmental Compound Risk: project-defined index combining AQI and heat scores
- Personalized Caution Level: adjusted for health profile and planned activity
- Timestamped text report saved to `outputs/`
- Cumulative CSV session log at `outputs/dfw_session_log.csv`
- Single-session interactive Folium map with color-coded risk marker
- Multi-session log map from all recorded sessions
- DFW batch data collection: 92 locations across 10 counties
- Three spatial interpolation demonstration maps (heat index, AQI, compound risk)
- Four Jupyter notebooks for workflow walkthroughs and demos
- Streamlit browser interface at `http://localhost:8501`
- Deployable to Streamlit Community Cloud

---

## Key Data Sources

| Source | Role | Reference |
|--------|------|-----------|
| EPA AirNow API | Real-time AQI data | https://docs.airnowapi.org/ |
| Open-Meteo | Temperature and humidity | https://open-meteo.com/ |
| NWS Rothfusz equation | Heat index formula | https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml |
| EPA AQI Basics | AQI category definitions | https://www.airnow.gov/aqi/aqi-basics/ |
| NWS Heat Index | Heat risk thresholds | https://www.weather.gov/safety/heat-index |
| Nominatim / geopy | Address and landmark geocoding | https://nominatim.org/ |

See `REFERENCES.md` for full citations.

---

## Development Notes

- Target area: Dallas–Fort Worth metro, Texas
- Language: Python 3
- Primary APIs: AirNow (EPA), Open-Meteo
- API key stored securely in `.env` — never hardcoded
- Environmental Compound Risk is a project-defined decision rule, not an official
  EPA, NWS, NOAA, or CDC regulatory classification
- This project is an independent implementation; it does not copy any reference project

---

## AI and Reference Use Disclosure

- AI assistance was used during this project for planning, debugging, documentation
  organization, and code refinement.
- General environmental-health advisory workflow examples were reviewed for inspiration
  during the design phase.
- The DFW Environmental Health Risk Advisor was independently implemented.
- The final project has its own DFW-focused data workflow, heat index calculation,
  Environmental Compound Risk logic, Personalized Caution Level logic, Streamlit
  interface, DFW sampling framework, maps, interpolation outputs, testing summary,
  and documentation.
- No external code or wording was copied directly into this project.
