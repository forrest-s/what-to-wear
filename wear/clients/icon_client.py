"""
Client for the Weather Icon microservice. The service must be running on port 5003.
"""
import requests

SERVICE_URL = "http://127.0.0.1:5003/icon"

def get_icon(code):
    """Return (icon dict, None) or (None, error message)."""
    try:
        resp = requests.get(SERVICE_URL, params={"code": code}, timeout=5)
    except requests.RequestException:
        return None, "the weather icon service isn't running on port 5003."

    # a reply that isn't JSON, like an HTML error page
    try:
        data = resp.json()
    except ValueError:
        return None, f"unexpected reply from the weather icon service (HTTP {resp.status_code})."

    if resp.status_code == 200:
        return data, None
    return None, data.get("message", f"weather icon service error (HTTP {resp.status_code}).")