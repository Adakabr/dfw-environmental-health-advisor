# geocoder.py
# Converts a DFW city name, ZIP code, street address, or landmark into
# latitude and longitude.
# Uses a local DFW dictionary as the primary lookup (fast, no network).
# Falls back to geopy Nominatim for unrecognized inputs.
# Validates that the result falls within the DFW metro bounding box.


# Approximate bounding box for the DFW metro area
DFW_BOUNDS = {
    "north": 33.80,
    "south": 32.20,
    "east":  -96.20,
    "west":  -98.10,
}

# Dictionary of major DFW cities with approximate center coordinates
# Keys are lowercase city names for case-insensitive matching
DFW_CITIES = {
    "dallas":              (32.7767, -96.7970, "Dallas, TX"),
    "fort worth":          (32.7555, -97.3308, "Fort Worth, TX"),
    "arlington":           (32.7357, -97.1081, "Arlington, TX"),
    "plano":               (33.0198, -96.6989, "Plano, TX"),
    "irving":              (32.8140, -96.9489, "Irving, TX"),
    "garland":             (32.9126, -96.6389, "Garland, TX"),
    "frisco":              (33.1507, -96.8236, "Frisco, TX"),
    "mckinney":            (33.1972, -96.6397, "McKinney, TX"),
    "mesquite":            (32.7668, -96.5992, "Mesquite, TX"),
    "carrollton":          (32.9537, -96.8903, "Carrollton, TX"),
    "denton":              (33.2148, -97.1331, "Denton, TX"),
    "richardson":          (32.9483, -96.7299, "Richardson, TX"),
    "lewisville":          (33.0462, -96.9942, "Lewisville, TX"),
    "grand prairie":       (32.7460, -97.0211, "Grand Prairie, TX"),
    "allen":               (33.1032, -96.6706, "Allen, TX"),
    "flower mound":        (33.0146, -97.0969, "Flower Mound, TX"),
    "north richland hills":(32.8343, -97.2289, "North Richland Hills, TX"),
    "euless":              (32.8371, -97.0819, "Euless, TX"),
    "rowlett":             (32.9029, -96.5638, "Rowlett, TX"),
    "mansfield":           (32.5632, -97.1413, "Mansfield, TX"),
    "wylie":               (33.0151, -96.5388, "Wylie, TX"),
    "grapevine":           (32.9343, -97.0789, "Grapevine, TX"),
    "cedar hill":          (32.5885, -96.9561, "Cedar Hill, TX"),
    "desoto":              (32.5898, -96.8572, "DeSoto, TX"),
    "bedford":             (32.8440, -97.1434, "Bedford, TX"),
    "southlake":           (32.9401, -97.1336, "Southlake, TX"),
    "coppell":             (32.9543, -97.0139, "Coppell, TX"),
    "hurst":               (32.8234, -97.1705, "Hurst, TX"),
    "keller":              (32.9343, -97.2289, "Keller, TX"),
    "the colony":          (33.0868, -96.8894, "The Colony, TX"),
    "rockwall":            (32.9293, -96.4597, "Rockwall, TX"),
    "colleyville":         (32.8887, -97.1502, "Colleyville, TX"),
    "duncanville":         (32.6518, -96.9083, "Duncanville, TX"),
    "waxahachie":          (32.3868, -96.8486, "Waxahachie, TX"),
    "burleson":            (32.5421, -97.3208, "Burleson, TX"),
    "cleburne":            (32.3504, -97.3864, "Cleburne, TX"),
    "corsicana":           (32.0954, -96.4689, "Corsicana, TX"),
    "ennis":               (32.3290, -96.6252, "Ennis, TX"),
    "kaufman":             (32.5893, -96.3058, "Kaufman, TX"),
    "weatherford":         (32.7596, -97.7975, "Weatherford, TX"),
    "azle":                (32.8990, -97.5461, "Azle, TX"),
    "saginaw":             (32.8596, -97.3636, "Saginaw, TX"),
    "watauga":             (32.8579, -97.2539, "Watauga, TX"),
    "haltom city":         (32.7990, -97.2697, "Haltom City, TX"),
    "forest hill":         (32.6732, -97.2697, "Forest Hill, TX"),
    "benbrook":            (32.6818, -97.4625, "Benbrook, TX"),
    "lake worth":          (32.8085, -97.4364, "Lake Worth, TX"),
}

# Common DFW ZIP codes with coordinates
DFW_ZIPS = {
    "75201": (32.7767, -96.7970, "Dallas 75201"),
    "75202": (32.7757, -96.7991, "Dallas 75202"),
    "75204": (32.7963, -96.7867, "Dallas 75204"),
    "75205": (32.8325, -96.7853, "Dallas 75205"),
    "75206": (32.8307, -96.7583, "Dallas 75206"),
    "75214": (32.8251, -96.7265, "Dallas 75214"),
    "75218": (32.8492, -96.6943, "Dallas 75218"),
    "75219": (32.8129, -96.8139, "Dallas 75219"),
    "75220": (32.8664, -96.8647, "Dallas 75220"),
    "75230": (32.8933, -96.7556, "Dallas 75230"),
    "75240": (32.9289, -96.7817, "Dallas 75240"),
    "75251": (32.9022, -96.7346, "Dallas 75251"),
    "76102": (32.7555, -97.3308, "Fort Worth 76102"),
    "76103": (32.7368, -97.2941, "Fort Worth 76103"),
    "76107": (32.7490, -97.3842, "Fort Worth 76107"),
    "76109": (32.7070, -97.3614, "Fort Worth 76109"),
    "76116": (32.7252, -97.4364, "Fort Worth 76116"),
    "76132": (32.6740, -97.3780, "Fort Worth 76132"),
    "76010": (32.7357, -97.1081, "Arlington 76010"),
    "76011": (32.7545, -97.0758, "Arlington 76011"),
    "76013": (32.7237, -97.1437, "Arlington 76013"),
    "75023": (33.0198, -96.6989, "Plano 75023"),
    "75024": (33.0657, -96.7267, "Plano 75024"),
    "75025": (33.0804, -96.6826, "Plano 75025"),
    "75034": (33.1507, -96.8236, "Frisco 75034"),
    "75035": (33.1561, -96.7809, "Frisco 75035"),
    "75069": (33.1972, -96.6397, "McKinney 75069"),
    "75070": (33.1832, -96.6897, "McKinney 75070"),
    "75039": (32.8140, -96.9489, "Irving 75039"),
    "75061": (32.8313, -96.9530, "Irving 75061"),
    "75080": (32.9483, -96.7299, "Richardson 75080"),
    "75081": (32.9624, -96.7126, "Richardson 75081"),
    "75082": (32.9756, -96.6901, "Richardson 75082"),
    "76201": (33.2148, -97.1331, "Denton 76201"),
    "76205": (33.2321, -97.1411, "Denton 76205"),
}


def _is_within_dfw(lat, lon):
    """Return True if the given coordinates are within the DFW bounding box."""
    return (DFW_BOUNDS["south"] <= lat <= DFW_BOUNDS["north"] and
            DFW_BOUNDS["west"] <= lon <= DFW_BOUNDS["east"])


def _try_city_lookup(location_str):
    """
    Try to match the input against the DFW cities dictionary.
    Returns (lat, lon, display_name) or None if not found.
    """
    key = location_str.lower().strip()
    # Remove common suffixes like ", TX" or ", Texas"
    key = key.replace(", texas", "").replace(", tx", "").strip()

    if key in DFW_CITIES:
        lat, lon, display_name = DFW_CITIES[key]
        return lat, lon, display_name

    # Partial match only for simple city-name-like inputs.
    # Guards:
    #   - Inputs with digits or commas are addresses — skip entirely.
    #   - "key in city_key": user typed a substring of a city name (e.g.,
    #     "richland" → "north richland hills"). Allowed for any word count.
    #   - "city_key in key": city name embedded in user input (e.g.,
    #     "downtown dallas"). Restricted to ≤3 words so that landmark names
    #     like "University of Texas at Dallas" (5 words) do not false-match
    #     the city of Dallas.
    if not any(c.isdigit() for c in key) and "," not in key:
        word_count = len(key.split())
        for city_key, (lat, lon, display_name) in DFW_CITIES.items():
            if key in city_key:
                return lat, lon, display_name
            if city_key in key and word_count <= 3:
                return lat, lon, display_name

    return None


def _try_zip_lookup(location_str):
    """
    Try to match the input as a DFW ZIP code.
    Returns (lat, lon, display_name) or None if not found.
    """
    zip_code = location_str.strip()
    if zip_code in DFW_ZIPS:
        lat, lon, display_name = DFW_ZIPS[zip_code]
        return lat, lon, display_name
    return None


def _try_nominatim(location_str):
    """
    Use geopy Nominatim to geocode the input.

    Geocoding strategy (three attempts, most constrained to least):
      1. DFW viewbox + bounded=True  — forces results inside the DFW box.
      2. DFW viewbox + bounded=False — prefers DFW but allows nearby results.
      3. Plain Texas/USA query       — catches edge cases outside the viewbox.

    Appends ', Texas, USA' when the input contains no state reference,
    to keep Nominatim focused on the correct state.

    Returns (lat, lon, display_name) or None if all attempts fail.
    """
    try:
        from geopy.geocoders import Nominatim

        geolocator = Nominatim(user_agent="dfw_environmental_health_advisor")

        # DFW viewbox: (NW corner, SE corner) as (lat, lon) pairs
        dfw_viewbox = [
            (DFW_BOUNDS["north"], DFW_BOUNDS["west"]),
            (DFW_BOUNDS["south"], DFW_BOUNDS["east"]),
        ]

        lower = location_str.lower()
        has_state = "tx" in lower or "texas" in lower
        query = location_str if has_state else location_str + ", Texas, USA"

        # Attempt 1: strict DFW-bounded search
        result = geolocator.geocode(
            query, viewbox=dfw_viewbox, bounded=True, timeout=10
        )

        # Attempt 2: DFW-preferred but not strictly bounded
        if result is None:
            result = geolocator.geocode(
                query, viewbox=dfw_viewbox, bounded=False, timeout=10
            )

        # Attempt 3: plain Texas query (no viewbox) — catch landmarks near DFW boundary
        if result is None and not has_state:
            result = geolocator.geocode(location_str + ", TX", timeout=10)

        if result:
            return result.latitude, result.longitude, result.address

    except ImportError:
        print("Note: geopy is not installed. Install it with: pip install geopy")
    except Exception as e:
        print(f"Geocoding service error: {e}")

    return None


def get_coordinates(location_str):
    """
    Convert a location string to latitude and longitude.

    Accepts:
      - City name         ("Dallas", "Richardson, TX")
      - ZIP code          ("75080", "76102")
      - Street address    ("800 W Campbell Rd, Richardson, TX")
      - Landmark/place    ("University of Texas at Dallas")

    Strategy:
      1. ZIP code (5 digits): local dictionary first, then Nominatim.
      2. City name: local dictionary first, then Nominatim.
      3. Address or landmark: Nominatim directly (DFW-viewbox biased).
      4. Validate that the result falls within the DFW metro bounding box.

    Parameters:
        location_str (str): Location entered by the user.

    Returns:
        tuple: (latitude, longitude, display_name)

    Raises:
        ValueError: If the location cannot be found or is outside the DFW area.
    """
    location_str = location_str.strip()
    result = None

    # Step 1: Check if it looks like a ZIP code (5 digits)
    if location_str.isdigit() and len(location_str) == 5:
        result = _try_zip_lookup(location_str)
        if result is None:
            # ZIP not in local dictionary; try Nominatim
            result = _try_nominatim(location_str + ", TX")

    else:
        # Step 2: Try city name dictionary
        result = _try_city_lookup(location_str)

        # Step 3: Try Nominatim if city not found locally
        if result is None:
            result = _try_nominatim(location_str)

    # Step 4: Validate location is within DFW
    if result is None:
        raise ValueError(
            f"Could not find '{location_str}'. "
            "Try a DFW city name (e.g., 'Dallas'), ZIP code (e.g., '75080'), "
            "street address (e.g., '800 W Campbell Rd, Richardson, TX'), "
            "or landmark (e.g., 'University of Texas at Dallas')."
        )

    lat, lon, display_name = result

    if not _is_within_dfw(lat, lon):
        raise ValueError(
            f"'{location_str}' appears to be outside the DFW metro area "
            f"(resolved to {lat:.4f}, {lon:.4f}). "
            "This tool covers the Dallas-Fort Worth region only. "
            "Try a city like Dallas, Fort Worth, Arlington, or Plano."
        )

    return lat, lon, display_name
