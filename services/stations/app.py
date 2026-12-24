"""
Station Lookup microservice. Turns a US weather station ID (KRDM) into a name,
state and coordinates, using the National Weather Service API.
Run: python app.py   (port 5006, or set PORT)
"""
import os
import re
from functools import lru_cache

import requests
from flask import Flask, jsonify

app = Flask(__name__)

API_URL = "https://api.weather.gov/stations"
API_TIMEOUT = 10
# the National Weather Service asks every client to name itself
HEADERS = {"User-Agent": "what-to-wear-services"}

STATION_ID = re.compile(r"[A-Z0-9]{4}")
# a station has no state of its own, but its county link ends in one (ORC017)
COUNTY_STATE = re.compile(r"/([A-Z]{2})C\d{3}$")

def fail(status, code, message):
    return jsonify(code=code, message=message), status

# stations don't move, so remember them. Failed requests raise and aren't kept.
@lru_cache(maxsize=1000)
def find_station(station_id):
    """Return the station as a dict, or None if there isn't one."""
    response = requests.get(f"{API_URL}/{station_id}", headers=HEADERS,
                            timeout=API_TIMEOUT)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    body = response.json()
    # GeoJSON puts longitude first
    lon, lat = body["geometry"]["coordinates"]
    # a few stations have no county, so their state is None
    county = COUNTY_STATE.search(body["properties"].get("county") or "")
    return {"id": station_id, "name": body["properties"]["name"],
            "state": county.group(1) if county else None,
            "latitude": lat, "longitude": lon}

@app.get("/stations/<station_id>")
def station(station_id):
    station_id = station_id.upper()
    if not STATION_ID.fullmatch(station_id):
        return fail(400, "BAD_REQUEST", "station IDs are 4 letters or numbers, like KRDM.")
    try:
        found = find_station(station_id)
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        app.logger.warning("National Weather Service request failed: %s", exc)
        return fail(502, "UPSTREAM_ERROR", "the station source isn't responding.")
    if found is None:
        return fail(404, "NOT_FOUND", f"no US weather station has the ID {station_id}.")
    return jsonify(found)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5006)))
