# risk_classifier.py
# Classifies air quality risk, heat risk, and compound (combined) risk.
#
# Classifications follow:
#   - EPA/AirNow AQI categories for air quality
#   - NWS heat index guidance for heat risk
#   - A compound decision rule combining both factors
#
# Each classification also returns a numeric score (1–6 for AQ, 1–5 for heat)
# so the compound rule can compare them programmatically.


# ---------------------------------------------------------------
# AIR QUALITY RISK — EPA/AirNow AQI breakpoints
# ---------------------------------------------------------------

AQI_CATEGORIES = [
    # (max_aqi, category_name, risk_label, score)
    (50,  "Good",                           "Low",      1),
    (100, "Moderate",                       "Moderate", 2),
    (150, "Unhealthy for Sensitive Groups", "Elevated", 3),
    (200, "Unhealthy",                      "High",     4),
    (300, "Very Unhealthy",                 "Very High",5),
    (500, "Hazardous",                      "Extreme",  6),
]


def classify_aqi_risk(aqi_value):
    """
    Classify the air quality risk level from a raw AQI value.

    Parameters:
        aqi_value (int or float): AQI number returned by AirNow.

    Returns:
        dict with keys:
            aqi_category (str): EPA category name (e.g., 'Moderate').
            aqi_risk (str): Risk label (e.g., 'Moderate').
            aqi_score (int): Numeric score 1–6 for use in compound rule.
    """
    for max_aqi, category, risk, score in AQI_CATEGORIES:
        if aqi_value <= max_aqi:
            return {
                "aqi_category": category,
                "aqi_risk": risk,
                "aqi_score": score,
            }

    # AQI above 500 is off-scale hazardous
    return {
        "aqi_category": "Hazardous",
        "aqi_risk": "Extreme",
        "aqi_score": 6,
    }


# ---------------------------------------------------------------
# HEAT RISK — NWS heat index thresholds
#
# Exact boundaries used in this project:
#   Below 80°F         → Low
#   80°F to 90°F       → Caution
#   91°F to 103°F      → Extreme Caution
#   104°F to 124°F     → Danger
#   125°F and above    → Extreme Danger
#
# The heat risk label always reflects only the heat index value.
# Health profile sensitivity affects compound risk only (see below).
# ---------------------------------------------------------------

# Health profiles treated as sensitive groups for compound risk purposes.
# Profiles 2, 3, 4, and 5 receive an elevated compound risk tier.
SENSITIVE_PROFILES = {2, 3, 4, 5}


def classify_heat_risk(heat_index_f, health_profile):
    """
    Classify the heat risk level from the calculated heat index value.

    Classification follows the exact NWS thresholds regardless of health
    profile. The is_sensitive flag is returned so classify_compound_risk()
    can apply sensitivity adjustments at the compound level only.

    Parameters:
        heat_index_f (float): Heat index in degrees Fahrenheit
                              (output of calculate_heat_index()).
        health_profile (int): User's health profile selection (1–5).

    Returns:
        dict with keys:
            heat_risk (str): Risk label based solely on heat index value.
            heat_score (int): Numeric score 1–5 for use in compound rule.
            heat_description (str): Brief description of possible health effects.
            is_sensitive (bool): True if health profile is in the sensitive group.
    """
    is_sensitive = health_profile in SENSITIVE_PROFILES

    # Apply exact NWS heat index thresholds.
    # "below 80" uses strict less-than so 80°F itself falls into Caution.
    if heat_index_f < 80:
        risk        = "Low"
        score       = 1
        description = "No significant heat stress expected."
    elif heat_index_f <= 90:
        risk        = "Caution"
        score       = 2
        description = "Fatigue possible with prolonged exposure and activity."
    elif heat_index_f <= 103:
        risk        = "Extreme Caution"
        score       = 3
        description = "Heat cramps and heat exhaustion are possible."
    elif heat_index_f <= 124:
        risk        = "Danger"
        score       = 4
        description = "Heat cramps and exhaustion likely; heatstroke possible."
    else:
        risk        = "Extreme Danger"
        score       = 5
        description = "Heatstroke highly likely with any continued exposure."

    return {
        "heat_risk":        risk,
        "heat_score":       score,
        "heat_description": description,
        "is_sensitive":     is_sensitive,
    }


# ---------------------------------------------------------------
# ENVIRONMENTAL COMPOUND RISK — combining AQ and heat only
#
# This is a pure measure of today's outdoor conditions.
# It does not account for the user's health profile or activity.
# ---------------------------------------------------------------

# Tier names in ascending order of severity (used by both compound functions)
COMPOUND_TIERS = ["Low", "Moderate", "High", "Very High", "Extreme"]


def _base_compound_tier(aqi_score, heat_score):
    """
    Determine the compound risk tier from AQI score (1–6) and heat score (1–5).
    Returns a tier index into COMPOUND_TIERS (0 = Low, 4 = Extreme).
    No health profile or activity adjustment is applied here.
    """

    # Good AQ (score 1)
    if aqi_score == 1:
        if heat_score <= 2:
            return 0  # Low
        elif heat_score == 3:
            return 1  # Moderate
        else:
            return 2  # High

    # Moderate AQ (score 2)
    elif aqi_score == 2:
        if heat_score == 1:
            return 0  # Low
        elif heat_score in (2, 3):
            return 1  # Moderate
        else:
            return 2  # High

    # Unhealthy for Sensitive Groups (score 3)
    elif aqi_score == 3:
        if heat_score <= 2:
            return 1  # Moderate
        elif heat_score == 3:
            return 2  # High
        else:
            return 2  # High

    # Unhealthy (score 4)
    elif aqi_score == 4:
        if heat_score >= 4:
            return 3  # Very High
        else:
            return 2  # High

    # Very Unhealthy (score 5)
    elif aqi_score == 5:
        return 3  # Very High

    # Hazardous (score 6)
    else:
        return 4  # Extreme


def classify_compound_risk(aqi_score, heat_score):
    """
    Calculate the Environmental Compound Risk from AQI and heat scores alone.

    This reflects current outdoor conditions without any adjustment for the
    user's health profile or activity. It answers: "How risky are conditions
    today for a typical person?"

    Parameters:
        aqi_score (int): Air quality risk score (1–6).
        heat_score (int): Heat risk score (1–5).

    Returns:
        dict with keys:
            env_compound_risk (str): Tier label (e.g., 'Low', 'High').
            env_compound_index (int): Index into COMPOUND_TIERS (0–4).
    """
    index = _base_compound_tier(aqi_score, heat_score)

    return {
        "env_compound_risk":  COMPOUND_TIERS[index],
        "env_compound_index": index,
    }


# ---------------------------------------------------------------
# PERSONALIZED CAUTION LEVEL — adds health profile and activity
#
# Starts from the Environmental Compound Risk and elevates the tier
# when the user's health profile or planned activity increases their
# personal exposure risk.
# ---------------------------------------------------------------

def classify_personalized_caution(env_compound_index, health_profile, activity_level):
    """
    Calculate the Personalized Caution Level for the user.

    Starts from the Environmental Compound Risk index and applies two
    adjustments:
      1. Sensitive health profile (profiles 2–5): elevate one tier.
      2. Vigorous or extended activity (levels 4–5) when the tier after
         step 1 is already Moderate or above: elevate one additional tier.

    This answers: "Given who I am and what I plan to do, how cautious
    should I be today?"

    Parameters:
        env_compound_index (int): Environmental Compound Risk index (0–4).
        health_profile (int): User's health profile selection (1–5).
        activity_level (int): User's activity level selection (1–5).

    Returns:
        dict with keys:
            personalized_caution (str): Tier label (e.g., 'Moderate').
            personalized_index (int): Index into COMPOUND_TIERS (0–4).
    """
    index = env_compound_index

    # Step 1: Sensitive health profiles elevate caution one tier.
    # Profiles 2–5 represent respiratory, cardiovascular, elderly/child,
    # and multiple conditions — all groups more vulnerable to environmental stressors.
    if health_profile in SENSITIVE_PROFILES:
        index = min(index + 1, 4)

    # Step 2: Vigorous or extended activity increases pollutant intake and
    # heat stress. Elevate one additional tier when conditions are already
    # at Moderate or above after the health profile adjustment.
    if activity_level >= 4 and index >= 1:
        index = min(index + 1, 4)

    return {
        "personalized_caution": COMPOUND_TIERS[index],
        "personalized_index":   index,
    }
