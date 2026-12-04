"""
Temperature helpers using the Unit Conversion microservice.
"""
from wear import display
from wear.clients.unit_client import convert

def c_to_f(temp_c):
    """Convert °C to °F. Return the °F value, or None if the service is down."""
    result, error = convert("temperature", temp_c, "C", "F")
    return None if error else result["value"]

def both_units(temp_f):
    """'45 °F (7.22 °C)', or just '45 °F' if the service is down."""
    result, error = convert("temperature", temp_f, "F", "C")
    if error:
        return display.fmt_temp(temp_f)
    return f"{display.fmt_temp(temp_f)} ({round(result['value'])} °C)"