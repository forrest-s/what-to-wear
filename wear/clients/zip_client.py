"""
Client for the ZIP Code Lookup microservice. The service must be running
on port 5007.
"""
import requests

SERVICE_URL = "http://127.0.0.1:5007/zipcodes"

def get_zip(zip_code):
    """Return (place dict, None) or (None, error message)."""
    try:
        resp = requests.get(f"{SERVICE_URL}/{zip_code}", timeout=15)
    except requests.RequestException:
        return None, "the ZIP code service isn't running on port 5007."

    # a reply that isn't JSON, like an HTML error page
    try:
        data = resp.json()
    except ValueError:
        return None, f"unexpected reply from the ZIP code service (HTTP {resp.status_code})."

    if resp.status_code == 200:
        return data, None
    return None, data.get("message", f"ZIP code service error (HTTP {resp.status_code}).")
