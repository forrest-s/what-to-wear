"""
ZIP Code Lookup microservice. Turns a US ZIP code (97756) into a town, state
and coordinates, using Zippopotam.us.
Run: python app.py   (port 5007, or set PORT)
"""
import os
import re
from functools import lru_cache

import requests
from flask import Flask, jsonify

app = Flask(__name__)

API_URL = "https://api.zippopotam.us/us"
API_TIMEOUT = 10

ZIP_CODE = re.compile(r"[0-9]{5}")

def fail(status, code, message):
    return jsonify(code=code, message=message), status

# ZIP codes rarely change, so remember them. Failed requests raise and aren't kept.
@lru_cache(maxsize=1000)
def find_zip(zip_code):
    """Return the ZIP code's place as a dict, or None if there isn't one."""
    response = requests.get(f"{API_URL}/{zip_code}", timeout=API_TIMEOUT)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    place = response.json()["places"][0]
    # coordinates come as text
    return {"zip": zip_code, "name": place["place name"],
            "state": place["state abbreviation"],
            "latitude": float(place["latitude"]),
            "longitude": float(place["longitude"])}

@app.get("/zipcodes/<zip_code>")
def zipcode(zip_code):
    if not ZIP_CODE.fullmatch(zip_code):
        return fail(400, "BAD_REQUEST", "ZIP codes are 5 digits, like 97756.")
    try:
        found = find_zip(zip_code)
    except (requests.RequestException, ValueError, LookupError, TypeError) as exc:
        app.logger.warning("Zippopotam.us request failed: %s", exc)
        return fail(502, "UPSTREAM_ERROR", "the ZIP code source isn't responding.")
    if found is None:
        return fail(404, "NOT_FOUND", f"couldn't find the ZIP code {zip_code}.")
    return jsonify(found)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5007)))
