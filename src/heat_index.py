# heat_index.py
# Calculates the heat index using the NWS Rothfusz regression equation.
# This is the only heat index formula used in this project.
#
# Formula source: National Weather Service
# https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml


def calculate_heat_index(temperature_f, relative_humidity):
    """
    Calculate heat index using the NWS Rothfusz regression equation.

    Parameters:
        temperature_f (float): Air temperature in degrees Fahrenheit.
        relative_humidity (float): Relative humidity as a percentage (e.g., 65, not 0.65).

    Returns:
        float: Heat index in degrees Fahrenheit, rounded to 1 decimal place.

    Note:
        This formula is most meaningful for warm and humid conditions
        (generally temperature >= 80 F and relative humidity >= 40%).
        This project focuses on DFW heat-risk situations where these
        conditions are common. The formula is applied for all temperatures
        in this version. Results below 80 F carry limited practical
        meaning for heat risk purposes.
    """

    T = temperature_f
    RH = relative_humidity

    # NWS Rothfusz regression equation — exact coefficients as specified
    HI = (-42.379
          + (2.04901523 * T)
          + (10.14333127 * RH)
          - (.22475541 * T * RH)
          - (.00683783 * T * T)
          - (.05481717 * RH * RH)
          + (.00122874 * T * T * RH)
          + (.00085282 * T * RH * RH)
          - (.00000199 * T * T * RH * RH))

    return round(HI, 1)


def celsius_to_fahrenheit(celsius):
    """Convert degrees Celsius to degrees Fahrenheit."""
    return round((celsius * 9 / 5) + 32, 1)
