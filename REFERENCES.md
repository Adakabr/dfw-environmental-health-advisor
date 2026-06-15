# References

Sources used in the DFW Environmental Health Risk Advisor project.
Citations are formatted in APA 7th edition style.

---

## Air Quality

**AQI categories and sensitive-group definitions:**

U.S. Environmental Protection Agency. (n.d.). *AQI basics*. AirNow.
https://www.airnow.gov/aqi/aqi-basics/

U.S. Environmental Protection Agency. (2018). *Technical assistance document for the
reporting of daily air quality — the Air Quality Index (AQI)* (EPA-454/B-18-007).
https://www.airnow.gov/sites/default/files/2020-05/aqi-technical-assistance-document-sept2018.pdf

**AirNow API (data source for this project):**

U.S. Environmental Protection Agency. (n.d.). *AirNow API*.
https://docs.airnowapi.org/

---

## Heat Index

**Rothfusz regression equation (used in src/heat_index.py):**

National Weather Service, National Oceanic and Atmospheric Administration. (n.d.).
*The heat index equation*. Weather Prediction Center.
https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml

Rothfusz, L. P. (1990). *The heat index 'equation' (or, more than you ever wanted to
know about heat index)*. NWS Technical Attachment SR 90-23. National Weather Service,
Southern Region Headquarters, Fort Worth, TX.
https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml

**Heat index safety thresholds (used in src/risk_classifier.py):**

National Weather Service, National Oceanic and Atmospheric Administration. (n.d.).
*Heat index*. https://www.weather.gov/safety/heat-index

---

## Public Health — Heat and Sensitive Groups

Centers for Disease Control and Prevention. (2024). *Extreme heat*. U.S. Department
of Health and Human Services. https://www.cdc.gov/extreme-heat/

> Used for: general public-health rationale that older adults, children, and people
> with chronic conditions face elevated risk from heat stress; basis for the
> Personalized Caution Level adjustment for sensitive health profiles.

---

## Weather Data API

Open-Meteo. (n.d.). *Open-Meteo weather API documentation*.
https://open-meteo.com/en/docs

> Used for: real-time temperature (°F) and relative humidity (%) retrieval in
> src/api_weather.py. No API key is required.

---

## Geocoding

OpenStreetMap contributors. (n.d.). *Nominatim*. https://nominatim.org/

> Used for: address, landmark, and ZIP-code geocoding fallback in src/geocoder.py
> when the input is not found in the local DFW city/ZIP dictionary.

geopy development team. (n.d.). *geopy documentation*. Read the Docs.
https://geopy.readthedocs.io/en/stable/

> Used for: Python interface to the Nominatim geocoding service.

---

## Python Libraries

The following open-source libraries are used in this project. Version numbers are
specified in requirements.txt.

| Library | Purpose |
|---------|---------|
| `requests` | HTTP calls to AirNow and Open-Meteo APIs |
| `python-dotenv` | Loading the AirNow API key from `.env` |
| `geopy` | Nominatim geocoding |
| `pandas` | Batch data handling and CSV I/O |
| `folium` | Interactive HTML maps |
| `numpy` | Grid computation for interpolation |
| `scipy` | Spatial interpolation (`griddata`) |
| `matplotlib` | Colormap generation for interpolation images |
| `pillow` | RGBA image encoding for embedded map overlays |
| `streamlit` | Browser interface |

---

## Notes on Environmental Compound Risk

The **Environmental Compound Risk** index used in this project is a project-defined
decision rule. It is **not** an official EPA, NWS, NOAA, or CDC regulatory
classification and has not been validated against clinical or epidemiological outcomes.

The rationale for combining air quality and heat as co-occurring stressors draws
conceptually on the EPA's recognition that sensitive groups are affected by both ozone
and heat (U.S. EPA, n.d.), and on NWS/CDC guidance about the health effects of elevated
heat index values (National Weather Service, n.d.; CDC, 2024). The specific scoring
thresholds and tier boundaries were defined by the student author for educational purposes.
