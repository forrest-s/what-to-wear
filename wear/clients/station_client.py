"""
Client for the Station Lookup microservice. The service must be running
on port 5006 (start it with: $env:PORT = "5006"; python app.py).
"""
import requests

SERVICE_URL = "http://127.0.0.1:5006/stations"

def get_station(station_id):
    """Return (station dict, None) or (None, error message)."""
    try:
        resp = requests.get(f"{SERVICE_URL}/{station_id}", timeout=15)
    except requests.RequestException:
        return None, "the station lookup service isn't running on port 5006."

    data = resp.json()
    if resp.status_code == 200:
        return data, None
    return None, data["message"]