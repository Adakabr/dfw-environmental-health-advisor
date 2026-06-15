# Data Sources and Classifications — DFW Environmental Health Risk Advisor

---

## 1. EPA / AirNow AQI Categories

The Air Quality Index (AQI) is a standardized scale used by the U.S. Environmental Protection
Agency to communicate daily air quality to the public. Higher values indicate greater health risk.

| AQI Range   | Category                        | Color  | Who Is Affected                                      |
|-------------|----------------------------------|--------|------------------------------------------------------|
| 0 – 50      | Good                            | Green  | Air quality is satisfactory; little or no risk.      |
| 51 – 100    | Moderate                        | Yellow | Acceptable quality; some pollutants may affect a very small number of unusually sensitive people. |
| 101 – 150   | Unhealthy for Sensitive Groups  | Orange | Sensitive groups (children, elderly, asthma/heart conditions) may experience effects. |
| 151 – 200   | Unhealthy                       | Red    | Everyone may begin to experience health effects.     |
| 201 – 300   | Very Unhealthy                  | Purple | Health alert: everyone may experience serious effects. |
| 301 – 500   | Hazardous                       | Maroon | Health emergency; entire population is likely affected. |

Primary pollutants tracked: PM2.5, PM10, Ozone (O3), NO2, SO2, CO.

Source: EPA AirNow — https://www.airnow.gov/aqi/aqi-basics/

---

## 2. National Weather Service Heat Index Equation

The heat index (also called the "apparent temperature" or "feels-like temperature") combines
air temperature and relative humidity to estimate how hot conditions feel to the human body.

**NWS Rothfusz Regression Equation (used when T >= 80°F and RH >= 40%):**

```
HI = -42.379
   + 2.04901523 * T
   + 10.14333127 * RH
   - 0.22475541 * T * RH
   - 0.00683783 * T^2
   - 0.05481717 * RH^2
   + 0.00122874 * T^2 * RH
   + 0.00085282 * T * RH^2
   - 0.00000199 * T^2 * RH^2
```

Where:
- T = air temperature in degrees Fahrenheit
- RH = relative humidity as a percentage (e.g., 65, not 0.65)
- HI = heat index in degrees Fahrenheit

**Adjustment notes from NWS:**
- If RH < 13% and T is between 80°F and 112°F, subtract an adjustment factor.
- If RH > 85% and T is between 80°F and 87°F, add an adjustment factor.
- For temperatures below 80°F, use the simpler Steadman formula or report actual temperature.

Source: National Weather Service — https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml

---

## 3. Heat Risk Categories

Based on the NWS heat index value, risk is classified as follows:

| Heat Index (°F) | Risk Category   | Possible Health Effects                                                      |
|-----------------|-----------------|------------------------------------------------------------------------------|
| Below 80        | Low             | No significant heat-related risk for most people.                            |
| 80 – 90         | Caution         | Fatigue possible with prolonged exposure and physical activity.               |
| 91 – 103        | Extreme Caution | Heat cramps and heat exhaustion possible.                                    |
| 104 – 124       | Danger          | Heat cramps and heat exhaustion likely; heatstroke possible.                 |
| 125 and above   | Extreme Danger  | Heatstroke highly likely with continued exposure.                            |

Sensitive groups (elderly, very young children, people with heart or lung conditions) face
elevated risk at lower thresholds and should apply the next-higher category.

Source: NWS Heat Safety — https://www.weather.gov/safety/heat-index

---

## 4. Compound Air Quality and Heat Risk Decision Rule

When a person is exposed to both poor air quality and high heat simultaneously, the combined
physiological burden is greater than either factor alone. This project uses the following
compound exposure rule to elevate overall risk:

**Rule Logic:**

| Air Quality Risk Level          | Heat Risk Level     | Compound Risk Tier      |
|---------------------------------|---------------------|--------------------------|
| Good                            | Low / Caution       | Low                      |
| Good                            | Extreme Caution+    | Moderate                 |
| Moderate                        | Low                 | Low                      |
| Moderate                        | Caution+            | Moderate                 |
| Unhealthy for Sensitive Groups  | Any                 | High (Sensitive) / Moderate (General) |
| Unhealthy for Sensitive Groups  | Extreme Caution+    | High                     |
| Unhealthy                       | Any                 | High                     |
| Very Unhealthy or Hazardous     | Any                 | Very High / Extreme      |
| Any                             | Danger or Extreme Danger | High (escalates to Very High/Extreme with poor AQ) |

**Core principle:** If both AQI and heat index independently exceed "moderate" thresholds,
the compound tier is elevated at least one level above the higher of the two individual risks.

---

## 5. Possible APIs

### AirNow API (EPA)
- Provider: U.S. Environmental Protection Agency
- Data: Real-time and forecast AQI by zip code, city, or lat/lon
- Registration: Free API key required at https://docs.airnowapi.org/
- Relevant endpoint: `/observation/zipCode/current/` or `/observation/latLong/current/`
- Format: JSON or CSV
- Limitations: Updated hourly; may have gaps for some rural zip codes

### Open-Meteo
- Provider: Open-Meteo (open-source, no API key required for basic use)
- Data: Current weather including temperature, relative humidity, wind speed, apparent temperature
- Relevant endpoint: `/v1/forecast` with latitude/longitude parameters
- Format: JSON
- Limitations: Forecast-based; not always identical to NWS observed station data

### National Weather Service (NWS) API
- Provider: National Oceanic and Atmospheric Administration (NOAA)
- Data: Current observations, forecasts, alerts; uses lat/lon or NWS office/zone identifiers
- Registration: No API key required; please include a User-Agent header per NWS policy
- Relevant endpoint: `https://api.weather.gov/points/{lat},{lon}` then `/stations` and `/observations`
- Format: JSON (GeoJSON)
- Limitations: U.S. only; observation coverage depends on nearest station

### PurpleAir
- Provider: PurpleAir (network of low-cost particulate sensors)
- Data: Real-time PM2.5 and PM10 from community sensors; higher spatial density than AirNow
- Registration: API key required; academic/student access available
- Relevant endpoint: PurpleAir API v1 — sensor data by bounding box or sensor ID
- Format: JSON
- Limitations: Community sensors are not EPA-certified; data quality varies by sensor and conditions;
  EPA conversion factors (e.g., US EPA 2021 correction equation) are recommended for PM2.5 values

---

## Notes on Data Reliability

- AirNow is the official government source and is always the primary reference for AQI values.
- PurpleAir can supplement AirNow in areas where official monitor coverage is sparse.
- NWS observations are the authoritative source for temperature and humidity.
- Open-Meteo is a practical fallback when NWS station coverage is insufficient for a given location.
