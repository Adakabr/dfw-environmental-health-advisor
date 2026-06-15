# user_input.py
# Collects the three user inputs: location, health profile, and outdoor activity.
# All prompts use numbered menus for beginner-friendly interaction.


# Health profile descriptions shown to the user
HEALTH_PROFILES = {
    1: "General population — no specific health concerns",
    2: "Respiratory condition (asthma, COPD, allergies, bronchitis)",
    3: "Cardiovascular condition (heart disease, hypertension)",
    4: "Sensitive population (age 65 or older, or child under 13)",
    5: "Multiple conditions or heightened sensitivity",
}

# Short labels used in reports and CSV output
HEALTH_PROFILE_LABELS = {
    1: "General Population",
    2: "Respiratory Condition",
    3: "Cardiovascular Condition",
    4: "Sensitive Population (Age/Child)",
    5: "Multiple/Heightened Sensitivity",
}

# Activity level descriptions shown to the user
ACTIVITY_LEVELS = {
    1: "Brief errand or short outing (under 15 minutes)",
    2: "Light activity — leisurely walk, yard work, gardening (15–60 minutes)",
    3: "Moderate activity — jogging, cycling, recreational sports (1–2 hours)",
    4: "Vigorous exercise — running, competitive sports, intense training (2+ hours)",
    5: "Extended outdoor work — occupational or prolonged exposure (half-day or more)",
}

# Short labels used in reports and CSV output
ACTIVITY_LABELS = {
    1: "Brief Errand (< 15 min)",
    2: "Light Activity (15-60 min)",
    3: "Moderate Activity (1-2 hrs)",
    4: "Vigorous Exercise (2+ hrs)",
    5: "Extended Outdoor Work",
}


def get_user_location():
    """
    Prompt the user to enter their DFW location.
    Accepts a city name, ZIP code, or address.
    Returns the location string as entered.
    """
    print("\n" + "=" * 60)
    print("STEP 1 OF 3 — YOUR LOCATION")
    print("=" * 60)
    print("\nEnter your location in the Dallas-Fort Worth area.")
    print("You can type a city name, ZIP code, street address, or landmark.\n")
    print("Examples:")
    print("  Dallas")
    print("  75080")
    print("  800 W Campbell Rd, Richardson, TX")
    print("  University of Texas at Dallas")

    while True:
        location = input("\nYour DFW location: ").strip()
        if location:
            return location
        print("Please enter a location to continue.")


def get_health_profile():
    """
    Display the health profile menu and return the user's selection (1–5).
    """
    print("\n" + "=" * 60)
    print("STEP 2 OF 3 — YOUR HEALTH PROFILE")
    print("=" * 60)
    print("\nSelect the option that best describes your health status:\n")

    for number, description in HEALTH_PROFILES.items():
        print(f"  {number}. {description}")

    while True:
        try:
            choice = int(input("\nEnter your choice (1–5): "))
            if 1 <= choice <= 5:
                return choice
        except ValueError:
            pass
        print("Please enter a number between 1 and 5.")


def get_outdoor_activity():
    """
    Display the outdoor activity menu and return the user's selection (1–5).
    """
    print("\n" + "=" * 60)
    print("STEP 3 OF 3 — YOUR PLANNED OUTDOOR ACTIVITY")
    print("=" * 60)
    print("\nWhat is your planned outdoor activity today?\n")

    for number, description in ACTIVITY_LEVELS.items():
        print(f"  {number}. {description}")

    while True:
        try:
            choice = int(input("\nEnter your choice (1–5): "))
            if 1 <= choice <= 5:
                return choice
        except ValueError:
            pass
        print("Please enter a number between 1 and 5.")


def collect_all_inputs():
    """
    Run all three input prompts in order and return results as a dictionary.

    Returns:
        dict with keys: location_raw, health_profile, health_label,
                        activity_level, activity_label
    """
    print("\n" + "=" * 60)
    print("  DFW ENVIRONMENTAL HEALTH RISK ADVISOR")
    print("=" * 60)
    print("This tool retrieves real-time air quality and weather data")
    print("for your DFW location and gives you a personalized outdoor")
    print("health recommendation based on your profile and activity.")

    location_raw = get_user_location()
    health_profile = get_health_profile()
    activity_level = get_outdoor_activity()

    return {
        "location_raw": location_raw,
        "health_profile": health_profile,
        "health_label": HEALTH_PROFILE_LABELS[health_profile],
        "activity_level": activity_level,
        "activity_label": ACTIVITY_LABELS[activity_level],
    }
