"""
Client for the Unit Conversion microservice. The service must be running.
"""
import requests

SERVICE_URL = "http://127.0.0.1:5005/api/convert"

def convert(unit_type, value, from_unit, to_unit):
    """Return (result dict, None) or (None, error message)."""
    payload = {"type": unit_type, "value": value, "from": from_unit, "to": to_unit}
    try:
        response = requests.post(SERVICE_URL, json=payload, timeout=5)
    except requests.RequestException as exc:
        return None, f"could not reach unit conversion service: {exc}"

    body = response.json()
    if response.status_code == 200:
        return body, None
    return None, f"{body['code']}: {body['error']}"