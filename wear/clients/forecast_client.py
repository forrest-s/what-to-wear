"""
Client for the Weather Forecast microservice. The service must be running
on port 5001.
"""
import requests

SERVICE_URL = "http://localhost:5001/forecast"

def get_forecast(lat, lon, units="imperial", days=3):
    params = {"lat": lat, "lon": lon, "units": units, "days": days}
    try:
        response = requests.get(SERVICE_URL, params=params, timeout=6)
    except requests.RequestException as exc:
        return None, f"could not reach forecast service: {exc}"

    try:
        body = response.json()
    except ValueError:
        return None, f"Unexpected response from forecast service (HTTP {response.status_code})"

    if response.status_code == 200:
        return body, None
    return None, body.get("error", f"forecast service error (HTTP {response.status_code})")
