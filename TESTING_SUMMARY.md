# Testing Summary

This document summarizes the logic tests used to verify the DFW Environmental Health Risk Advisor after the Phase 7 update, which separated Environmental Compound Risk from Personalized Caution Level.

The heat index formula in `src/heat_index.py` was not changed at any point during
testing. All heat index values below are outputs of the NWS Rothfusz equation
applied to the stated temperature and humidity inputs.

---

## Scenario Tests

All three scenarios were run using the following modules:
`heat_index`, `risk_classifier`, and `recommender`.

---

### Scenario 1: Good AQI + Low Heat + Respiratory Condition

| Input | Value |
|---|---|
| AQI | 35 |
| Temperature | 72.0°F |
| Relative Humidity | 50% |
| Calculated Heat Index | 76.9°F |
| Health Profile | 2 — Respiratory condition |
| Activity Level | 2 — Light activity (15–60 min) |

| Output | Expected | Result |
|---|---|---|
| AQI Category | Good | Good |
| Heat Risk | Low | Low |
| Environmental Compound Risk | Low | Low |
| Personalized Caution Level | Moderate | Moderate |
| Recommendation Tier | 2 — PROCEED WITH AWARENESS | Pass |

**Why the outputs differ:** Environmental conditions are genuinely low risk.
The Personalized Caution Level rises to Moderate because the respiratory health
profile (profile 2) is a sensitive group; sensitive users receive one tier of
elevation above the environmental baseline. This separation is the purpose of
having two distinct outputs — users see the actual conditions alongside their
individual risk.

---

### Scenario 2: Good AQI + Low Heat + General Population

Same environmental inputs as Scenario 1; health profile changed to 1 (no
known conditions).

| Input | Value |
|---|---|
| AQI | 35 |
| Temperature | 72.0°F |
| Relative Humidity | 50% |
| Calculated Heat Index | 76.9°F |
| Health Profile | 1 — No known conditions |
| Activity Level | 2 — Light activity (15–60 min) |

| Output | Expected | Result |
|---|---|---|
| Environmental Compound Risk | Low | Low |
| Personalized Caution Level | Low | Low |
| Recommendation Tier | 1 — PROCEED | Pass |

**Note:** The Environmental Compound Risk is identical to Scenario 1 — it is
a property of conditions, not of the user. The Personalized Caution Level
stays Low because profile 1 receives no tier elevation, confirming that
the elevation logic applies only to sensitive profiles (2–5).

---

### Scenario 3: Moderate AQI + Extreme Caution Heat + Vigorous Exercise

| Input | Value |
|---|---|
| AQI | 75 |
| Temperature | 92.0°F |
| Relative Humidity | 55% |
| Calculated Heat Index | 101.4°F |
| Health Profile | 1 — No known conditions |
| Activity Level | 4 — Vigorous exercise (2+ hrs) |

| Output | Expected | Result |
|---|---|---|
| AQI Category | Moderate | Moderate |
| Heat Risk | Extreme Caution | Extreme Caution |
| Environmental Compound Risk | Moderate | Moderate |
| Personalized Caution Level | High | High |
| Recommendation Tier | 3 — USE CAUTION | Pass |

**Why the outputs differ:** Environmental conditions are Moderate. Profile 1
receives no health-profile elevation. However, vigorous exercise (activity
level 4) at a compound index of 1 (Moderate) triggers a one-tier elevation,
raising the Personalized Caution Level to High. The elevation applies when
activity level is 4 or 5 and the index is already Moderate or above.

---

## Heat Index Boundary Checks

These values represent heat index outputs (as calculated by the Rothfusz
equation), not raw temperature inputs. The classifier boundary in
`classify_heat_risk()` uses `heat_index_f < 80` for the Low threshold,
meaning a heat index of exactly 80.0°F falls into Caution.

| Heat Index Value | Expected Classification | Result |
|---|---|---|
| 79.9°F | Low | Low |
| 80.0°F | Caution | Caution |
| 81.0°F | Caution | Caution |
| 91.0°F | Extreme Caution | Extreme Caution |
| 104.0°F | Danger | Danger |
| 125.0°F | Extreme Danger | Extreme Danger |

**Test note on 80.0°F temperature input:** When 80.0°F is supplied as the
raw *temperature* (at 40% relative humidity), the Rothfusz formula returns a
heat index of 79.9°F, which classifies as Low. This is mathematically correct
and expected — the formula can return a heat index slightly below the input
temperature at lower humidity values. The classifier boundary itself is correct:
any heat index value of exactly 80.0°F classifies as Caution.

---

## Heat Index Formula

The NWS Rothfusz regression equation used throughout this project is:

```
HI = -42.379
     + (2.04901523  * T)
     + (10.14333127 * RH)
     - (0.22475541  * T  * RH)
     - (0.00683783  * T  * T)
     - (0.05481717  * RH * RH)
     + (0.00122874  * T  * T  * RH)
     + (0.00085282  * T  * RH * RH)
     - (0.00000199  * T  * T  * RH * RH)
```

Where `T` is temperature in °F and `RH` is relative humidity as a percentage.

This formula was not modified at any point. It is applied to all temperature
inputs. The heat index result is most meaningful when temperature is at or
above 80°F and relative humidity is at or above 40%.

---

## Files Verified

| File | Role |
|---|---|
| `src/heat_index.py` | Rothfusz formula — not changed |
| `src/risk_classifier.py` | AQI, heat, compound, and personalized classification |
| `src/recommender.py` | Recommendation text by tier, profile, and activity |
| `src/main.py` | Orchestrates all steps and builds session data |
| `src/report_writer.py` | Writes text report with both risk outputs |
| `src/csv_logger.py` | Logs both risk columns to CSV |
