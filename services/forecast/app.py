"""
Weather Forecast microservice. Daily forecasts from Open-Meteo.
Run: python app.py   (port 5001, or set PORT)
"""
import os
import time

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

API_URL = "https://api.open-meteo.com/v1/forecast"
# shorter than the 6 seconds What To Wear waits for this service
API_TIMEOUT = 5
MAX_DAYS = 7

# keep each forecast for 15 minutes so repeat visitors don't use up the free API
CACHE_SECONDS = 15 * 60
CACHE_MAX = 500
cache = {}

# units option -> Open-Meteo temperature unit
UNITS = {"imperial": "fahrenheit", "metric": "celsius"}

# WMO weather code -> summary
SUMMARIES = {
    0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Freezing fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    56: "Light freezing drizzle", 57: "Freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    66: "Light freezing rain", 67: "Freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light rain showers", 81: "Rain showers", 82: "Heavy rain showers",
    85: "Snow showers", 86: "Heavy snow showers",
    95: "Thunderstorms", 96: "Thunderstorms with hail",
    99: "Thunderstorms with heavy hail",
}

def fail(status, code, message):
    return jsonify(code=code, error=message), status

def read_number(name, low, high, kind=float, default=None):
    """Read a number from the query string. Raises ValueError if it's
    missing, not a number, or out of range."""
    raw = request.args.get(name, default)
    try:
        value = kind(raw)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number")
    # written this way so nan fails too
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return value

def rounded(value):
    return None if value is None else round(value)

def fetch_daily(lat, lon, units, days):
    """Get the forecast from Open-Meteo as a list of days."""
    response = requests.get(API_URL, timeout=API_TIMEOUT, params={
        "latitude": lat, "longitude": lon,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                 "precipitation_probability_max",
        "temperature_unit": UNITS[units],
        # days start at midnight at the location, not in UTC
        "timezone": "auto",
        "forecast_days": days,
    })
    response.raise_for_status()
    daily = response.json()["daily"]
    return [
        {
            "date": date,
            "high": rounded(high),
            "low": rounded(low),
            "precip_chance": chance,
            "weather_code": code,
            "summary": SUMMARIES.get(code, "Unknown"),
        }
        for date, high, low, chance, code in zip(
            daily["time"], daily["temperature_2m_max"],
            daily["temperature_2m_min"],
            daily["precipitation_probability_max"], daily["weather_code"])
    ]

@app.get("/forecast")
def forecast():
    try:
        # two decimals is about 1 km, so nearby requests share a cache entry
        lat = round(read_number("lat", -90, 90), 2)
        lon = round(read_number("lon", -180, 180), 2)
        days = read_number("days", 1, MAX_DAYS, int, "3")
    except ValueError as exc:
        return fail(400, "BAD_REQUEST", str(exc))
    units = request.args.get("units", "imperial")
    if units not in UNITS:
        return fail(400, "BAD_REQUEST", "units must be imperial or metric")

    key = (lat, lon, units, days)
    saved = cache.get(key)
    if saved and time.monotonic() - saved[0] < CACHE_SECONDS:
        daily = saved[1]
    else:
        try:
            daily = fetch_daily(lat, lon, units, days)
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            app.logger.warning("Open-Meteo request failed: %s", exc)
            return fail(502, "UPSTREAM_ERROR", "the weather source isn't responding")
        if len(cache) >= CACHE_MAX:
            cache.clear()
        cache[key] = (time.monotonic(), daily)

    return jsonify(lat=lat, lon=lon, units=units, daily=daily)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5001)))
