"""
Client for the Station Lookup microservice. The service must be running
on port 5006.
"""
import requests

SERVICE_URL = "http://127.0.0.1:5006/stations"

def get_station(station_id):
    """Return (station dict, None) or (None, error message)."""
    try:
        resp = requests.get(f"{SERVICE_URL}/{station_id}", timeout=15)
    except requests.RequestException:
        return None, "the station lookup service isn't running on port 5006."

    # a reply that isn't JSON, like an HTML error page
    try:
        data = resp.json()
    except ValueError:
        return None, f"unexpected reply from the station lookup service (HTTP {resp.status_code})."

    if resp.status_code == 200:
        return data, None
    return None, data.get("message", f"station lookup service error (HTTP {resp.status_code}).")