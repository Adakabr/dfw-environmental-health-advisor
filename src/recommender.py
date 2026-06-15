# recommender.py
# Generates a personalized outdoor health recommendation.
#
# The recommendation has three parts:
#   1. A tier title and base message (based on compound risk)
#   2. A health profile context sentence
#   3. An activity-specific guidance sentence
#
# Tiers 1–5 match the compound risk levels: Low, Moderate, High, Very High, Extreme


# ---------------------------------------------------------------
# BASE RECOMMENDATION TEMPLATES — one per compound risk tier
# ---------------------------------------------------------------

TIER_TEMPLATES = {
    1: {  # Compound risk: Low
        "title": "PROCEED — Conditions are favorable",
        "base": (
            "Current air quality and heat conditions in your area are within safe ranges. "
            "No special precautions are needed for most outdoor activities today."
        ),
    },
    2: {  # Compound risk: Moderate
        "title": "PROCEED WITH AWARENESS — Mild environmental stress",
        "base": (
            "Conditions are acceptable but mildly elevated. Most people can go outside without issue. "
            "Stay hydrated, take breaks as needed, and monitor how you feel."
        ),
    },
    3: {  # Compound risk: High
        "title": "USE CAUTION — Elevated environmental health risk",
        "base": (
            "Outdoor conditions pose a meaningful health risk today. "
            "Limit your time outside, avoid peak heat hours (10 AM – 4 PM), "
            "and take frequent water and shade breaks. "
            "People with respiratory or heart conditions should consider moving their activity indoors."
        ),
    },
    4: {  # Compound risk: Very High
        "title": "LIMIT OUTDOOR TIME — Significant environmental health risk",
        "base": (
            "Today's combined air quality and heat conditions are significantly elevated. "
            "Keep outdoor exposure to a minimum. Reschedule vigorous activity for early morning "
            "or after sunset. If you must go outside, limit it to short periods and return to "
            "air-conditioned space promptly. Sensitive individuals should remain indoors during peak hours."
        ),
    },
    5: {  # Compound risk: Extreme
        "title": "AVOID OUTDOORS — Dangerous environmental conditions",
        "base": (
            "Conditions are dangerous. Avoid all non-essential outdoor exposure. "
            "If you must go outside, limit exposure to a few minutes and return to an air-conditioned "
            "environment immediately. Seek emergency care if you experience chest pain, "
            "difficulty breathing, dizziness, or any sign of heat exhaustion or heatstroke."
        ),
    },
}


# ---------------------------------------------------------------
# HEALTH PROFILE CONTEXT SENTENCES
# ---------------------------------------------------------------

HEALTH_CONTEXT = {
    1: "No specific health-related modifications are needed for the general population at this tier.",
    2: (
        "Because you have a respiratory condition, air pollution can irritate your airways more "
        "quickly than it would for the general population. Keep any prescribed inhaler or "
        "medication accessible when outdoors."
    ),
    3: (
        "Because you have a cardiovascular condition, heat and air pollution can increase strain "
        "on your heart and blood vessels. Pay close attention to how you feel and stop activity "
        "immediately if you experience chest tightness, shortness of breath, or dizziness."
    ),
    4: (
        "Because you are in a sensitive age group (elderly or young child), your body regulates "
        "heat less efficiently and your respiratory system is more vulnerable to air pollutants. "
        "Apply this recommendation conservatively — err on the side of staying indoors."
    ),
    5: (
        "Because you have multiple health conditions or heightened sensitivity, today's conditions "
        "require extra caution. Consider treating this recommendation as one tier more serious "
        "than stated. Consult your healthcare provider about outdoor activity limits on days "
        "like today."
    ),
}


# ---------------------------------------------------------------
# ACTIVITY-SPECIFIC GUIDANCE SENTENCES
# ---------------------------------------------------------------

ACTIVITY_GUIDANCE = {
    # activity_level: {compound_tier_index: guidance_text}
    1: {  # Brief errand (< 15 min)
        0: "A brief errand is fine in these conditions.",
        1: "A brief errand is generally fine; choose a shaded route if possible.",
        2: "Keep your errand as short as possible and avoid lingering in direct sun.",
        3: "Limit your errand to only what is essential and return indoors quickly.",
        4: "Postpone non-essential errands until conditions improve.",
    },
    2: {  # Light activity (15–60 min)
        0: "Conditions are ideal for a walk, light gardening, or yard work.",
        1: "Light activity is fine. Drink water before, during, and after.",
        2: "Shorten your activity to 30 minutes or less. Wear light clothing and take shade breaks.",
        3: "Consider moving light activity to early morning (before 9 AM) or after 7 PM.",
        4: "Avoid prolonged outdoor activity. If you must, stay in shade and limit to 10–15 minutes.",
    },
    3: {  # Moderate activity (1–2 hrs)
        0: "Good conditions for jogging, cycling, or recreational sports.",
        1: "Moderate activity is reasonable. Hydrate well and take breaks if you feel fatigued.",
        2: "Reduce intensity and duration. A 30–45 minute session in shaded areas is safer than a full workout.",
        3: "Move your workout indoors or reschedule for early morning. Outdoor moderate exercise is not advised.",
        4: "Do not perform moderate outdoor exercise in these conditions. Use an indoor facility instead.",
    },
    4: {  # Vigorous exercise (2+ hrs)
        0: "Conditions support vigorous exercise. Stay hydrated and monitor for signs of heat fatigue.",
        1: "Vigorous exercise is possible but requires careful hydration and pacing.",
        2: "Consider moving vigorous training indoors or switching to a shorter, lower-intensity session.",
        3: "Do not perform vigorous outdoor exercise today. Conditions significantly increase risk of heat illness.",
        4: "All vigorous outdoor exercise should be postponed. This level of exertion in these conditions is dangerous.",
    },
    5: {  # Extended outdoor work (half-day+)
        0: "Conditions are manageable for extended outdoor work. Maintain regular hydration and breaks.",
        1: "For extended outdoor work, schedule mandatory hydration breaks every 20–30 minutes.",
        2: "Extended outdoor work is risky. Use a work-rest rotation, stay in shade when possible, and monitor co-workers.",
        3: "Extended outdoor work poses serious health risk today. Rotate workers frequently, ensure shade and water, and watch for heat illness symptoms.",
        4: "Extended outdoor work should not be conducted in these conditions. OSHA heat illness prevention guidelines apply.",
    },
}


def get_recommendation(personalized_index, health_profile, activity_level):
    """
    Build a complete, personalized recommendation from its three components.

    Parameters:
        personalized_index (int): Personalized Caution Level index
                                  (0=Low, 1=Moderate, 2=High, 3=Very High, 4=Extreme).
                                  This is the output of classify_personalized_caution(),
                                  not the raw Environmental Compound Risk.
        health_profile (int): User's health profile selection (1–5).
        activity_level (int): User's activity level selection (1–5).

    Returns:
        dict with keys:
            tier_number (int): 1–5 recommendation tier.
            tier_title (str): Short title for the recommendation.
            base_message (str): Core recommendation text.
            health_context (str): Health-profile-specific sentence.
            activity_guidance (str): Activity-specific guidance sentence.
            full_text (str): All three parts combined into one block.
    """
    tier_number = personalized_index + 1

    template = TIER_TEMPLATES[tier_number]
    base_message = template["base"]
    tier_title = template["title"]

    health_context = HEALTH_CONTEXT.get(health_profile, HEALTH_CONTEXT[1])
    activity_guidance = ACTIVITY_GUIDANCE[activity_level][personalized_index]

    full_text = (
        f"{base_message}\n\n"
        f"Health note: {health_context}\n\n"
        f"Activity guidance: {activity_guidance}"
    )

    return {
        "tier_number": tier_number,
        "tier_title": tier_title,
        "base_message": base_message,
        "health_context": health_context,
        "activity_guidance": activity_guidance,
        "full_text": full_text,
    }
