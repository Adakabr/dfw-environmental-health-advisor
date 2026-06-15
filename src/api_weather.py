# api_weather.py
# Retrieves current temperature and relative humidity from the Open-Meteo API.
#
# Open-Meteo is free and open-source — no API key required.
# Documentation: https://open-meteo.com/en/docs


import requests

# Open-Meteo forecast endpoint
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(latitude, longitude):
    """
    Fetch current temperature and relative humidity from Open-Meteo.

    Requests the 'current' weather block which includes temperature and
    relative humidity directly without needing to parse hourly arrays.

    Parameters:
        latitude (float): Latitude of the user's location.
        longitude (float): Longitude of the user's location.

    Returns:
        dict with keys:
            temperature_f (float): Current air temperature in degrees Fahrenheit.
            relative_humidity (float): Current relative humidity as a percentage.
            temperature_c (float): Current air temperature in degrees Celsius.
        Returns None if the request fails.
    """

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m",
        "temperature_unit": "fahrenheit",
        "timezone": "America/Chicago",
    }

    try:
        print("\n[Open-Meteo] Fetching weather data...")
        response = requests.get(OPEN_METEO_URL, params=params, timeout=15)

        if response.status_code != 200:
            print(f"[Open-Meteo] Error: API returned status code {response.status_code}.")
            return None

        data = response.json()

        # Navigate to the 'current' block in the response
        current = data.get("current")

        if not current:
            print("[Open-Meteo] No current weather data found in the API response.")
            return None

        temperature_f = current.get("temperature_2m")
        relative_humidity = current.get("relative_humidity_2m")

        if temperature_f is None or relative_humidity is None:
            print("[Open-Meteo] Missing temperature or humidity values in response.")
            return None

        # Also compute Celsius for display purposes
        temperature_c = round((temperature_f - 32) * 5 / 9, 1)

        print(f"[Open-Meteo] Temperature: {temperature_f}°F ({temperature_c}°C)")
        print(f"[Open-Meteo] Relative Humidity: {relative_humidity}%")

        return {
            "temperature_f": round(temperature_f, 1),
            "temperature_c": temperature_c,
            "relative_humidity": round(relative_humidity, 1),
        }

    except requests.exceptions.ConnectionError:
        print("[Open-Meteo] Error: Could not connect to the Open-Meteo API.")
        print("  Check your internet connection and try again.")
        return None

    except requests.exceptions.Timeout:
        print("[Open-Meteo] Error: The Open-Meteo API request timed out.")
        return None

    except Exception as e:
        print(f"[Open-Meteo] Unexpected error: {e}")
        return None
