"""
Forecast weather: turns the Weather Forecast microservice's response into
the temperature and condition the outfit rules use. No input() or printing.
"""
from wear.clients.forecast_client import get_forecast
from wear.clients.station_client import get_station
from wear.clients.zip_client import get_zip
from wear.outfit import TEMP_MAX, TEMP_MIN

# preset locations (name, state, lat, lon). The order sets the menu numbers.
LOCATIONS = [
    ("Redmond", "OR", 44.27, -121.17),
    ("Bend", "OR", 44.06, -121.31),
    ("Sisters", "OR", 44.29, -121.55),
    ("Sunriver", "OR", 43.88, -121.44),
    ("Prineville", "OR", 44.30, -120.83),
    ("Madras", "OR", 44.63, -121.13),
]

# common airport weather stations shown on the station ID screen (id, place)
COMMON_STATIONS = [
    ("KRDM", "Redmond, OR"),
    ("KBDN", "Bend, OR"),
    ("KPDX", "Portland, OR"),
    ("KEUG", "Eugene, OR"),
    ("KSLE", "Salem, OR"),
    ("KMFR", "Medford, OR"),
    ("KBOI", "Boise, ID"),
    ("KSEA", "Seattle, WA"),
    ("KSFO", "San Francisco, CA"),
    ("KLAX", "Los Angeles, CA"),
    ("KDEN", "Denver, CO"),
    ("KJFK", "New York, NY"),
]

# words in the forecast summary and the condition they map to, checked in
# order. Anything else (Clear, Partly cloudy, Overcast, Fog...) is clear.
SUMMARY_WORDS = [
    ("snow", "snow"),
    ("rain", "rain"),
    ("drizzle", "rain"),
    ("thunderstorm", "rain"),
]

def place_name(name, state):
    """Put the state next to the city: "Redmond, OR". Station names often have
    the airport after the city, so "Portland, Portland International Airport"
    becomes "Portland, OR - Portland International Airport"."""
    if not state:
        return name
    for separator in (", ", " - "):
        city, found, airport = name.partition(separator)
        if found:
            # the name already ends in a state ("Reagan National Airport, DC")
            if len(airport) == 2 and airport.isupper():
                return name
            return f"{city}, {state} - {airport}"
    return f"{name}, {state}"

def to_condition(summary):
    """Map a forecast summary ("Light rain") to a condition ("rain")."""
    text = summary.lower()
    for word, condition in SUMMARY_WORDS:
        if word in text:
            return condition
    return "clear"

def day_temp(day):
    """Average of the day's high and low. Uses the one that exists if the
    other is None, and returns None if both are missing."""
    temps = [t for t in (day["high"], day["low"]) if t is not None]
    if not temps:
        return None
    return round(sum(temps) / len(temps))

def todays_weather(lat, lon):
    """Get today's forecast.

    Returns ((temp, condition, today), None) on success, where today is the
    forecast day dict (date, high, low, precip_chance, summary), or
    (None, error message) on failure.
    """
    data, error = get_forecast(lat, lon, units="imperial", days=1)
    # the client's connection error includes the full requests exception,
    # too long for the screen, so replace it with a short message
    if error and error.startswith("could not reach"):
        return None, "the forecast service isn't running on port 5001."
    if error:
        return None, error

    today = data["daily"][0]
    temp = day_temp(today)
    if temp is None:
        return None, "the forecast has no temperature for today"
    if not TEMP_MIN <= temp <= TEMP_MAX:
        return None, f"forecast temperature {temp} °F is out of range"

    return (float(temp), to_condition(today["summary"]), today), None

def station_location(station_id):
    """Look up a station ID. Returns ((name, state, lat, lon), None) shaped
    like a preset town, or (None, error message). A few stations have no
    state, so it can be None."""
    # check it here so blanks and symbols never end up in the request's URL
    if not (len(station_id) == 4 and station_id.isascii() and station_id.isalnum()):
        return None, "Station IDs are 4 letters or numbers, like KRDM."
    station, error = get_station(station_id)
    if error:
        return None, error
    return (station["name"], station.get("state"), station["latitude"], station["longitude"]), None

def zip_location(zip_code):
    """Look up a US ZIP code. Returns ((name, state, lat, lon), None) shaped
    like a preset town, or (None, error message)."""
    # check it here so blanks and symbols never end up in the request's URL
    if not (len(zip_code) == 5 and zip_code.isascii() and zip_code.isdigit()):
        return None, "ZIP codes are 5 digits, like 97756."
    place, error = get_zip(zip_code)
    if error:
        return None, error
    return (place["name"], place["state"], place["latitude"], place["longitude"]), None
