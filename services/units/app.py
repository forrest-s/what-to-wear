"""
Unit Conversion microservice. Converts a value from one unit to another.
Run: python app.py
"""
import os

from flask import Flask, jsonify, request

app = Flask(__name__)

# how many of the base unit are in one of each unit
# length base is meters, weight base is kilograms, speed base is meters per second
FACTORS = {
    "length": {"m": 1, "km": 1000, "cm": 0.01, "mi": 1609.344, "ft": 0.3048, "in": 0.0254},
    "weight": {"kg": 1, "g": 0.001, "lb": 0.45359237, "oz": 0.028349523125},
    "speed": {"m/s": 1, "km/h": 1 / 3.6, "mph": 0.44704},
}

# temperature isn't a simple multiply, so it has its own units
TEMPERATURE_UNITS = ["C", "F", "K"]

# every unit for each type, used for lookups and error messages
UNITS = {"temperature": TEMPERATURE_UNITS}
UNITS.update({unit_type: list(units) for unit_type, units in FACTORS.items()})

class ConversionError(Exception):
    """Raised when the request can't be converted."""

    def __init__(self, message, code):
        super().__init__(message)
        self.message = message
        self.code = code

def find_unit(unit_type, unit):
    """Return the unit as it's spelled in UNITS (f -> F), case doesn't matter."""
    for known in UNITS[unit_type]:
        if known.lower() == str(unit).lower():
            return known
    raise ConversionError(
        f"unknown {unit_type} unit '{unit}', use one of: {', '.join(UNITS[unit_type])}",
        "UNKNOWN_UNIT")

def convert_temperature(value, from_unit, to_unit):
    """Convert a temperature by going through celsius."""
    # to celsius
    if from_unit == "F":
        celsius = (value - 32) * 5 / 9
    elif from_unit == "K":
        celsius = value - 273.15
    else:
        celsius = value
    # celsius to the unit asked for
    if to_unit == "F":
        return celsius * 9 / 5 + 32
    if to_unit == "K":
        return celsius + 273.15
    return celsius

def convert(unit_type, value, from_unit, to_unit):
    """Return (converted value, to unit). Raises ConversionError on bad input."""
    # check the type
    if unit_type not in UNITS:
        raise ConversionError(
            f"unknown type '{unit_type}', use one of: {', '.join(UNITS)}", "UNKNOWN_TYPE")
    # check the value, bool counts as an int in python so rule it out
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ConversionError("value must be a number", "INVALID_VALUE")

    from_unit = find_unit(unit_type, from_unit)
    to_unit = find_unit(unit_type, to_unit)

    # temperature has its own formulas
    if unit_type == "temperature":
        result = convert_temperature(value, from_unit, to_unit)
    # everything else, convert to the base unit then to the new unit
    else:
        factors = FACTORS[unit_type]
        result = value * factors[from_unit] / factors[to_unit]
    return round(result, 2), to_unit

def error_response(message, code, status):
    """Return an error as json with a code."""
    return jsonify({"error": message, "code": code}), status

@app.post("/api/convert")
def convert_route():
    """Read the json request, convert it, return the result."""
    data = request.get_json(silent=True)
    # body has to be a json object
    if not isinstance(data, dict):
        return error_response("request must be a JSON object", "INVALID_JSON", 400)

    # all four fields are required
    missing = [field for field in ("type", "value", "from", "to") if field not in data]
    if missing:
        return error_response(f"missing: {', '.join(missing)}", "MISSING_PARAMETER", 400)

    try:
        value, unit = convert(str(data["type"]).lower(), data["value"], data["from"], data["to"])
    except ConversionError as e:
        return error_response(e.message, e.code, 400)

    return jsonify({"value": value, "unit": unit}), 200

@app.get("/health")
def health():
    """Return ok when the service is running."""
    return jsonify({"status": "ok"}), 200

# error codes
@app.errorhandler(404)
def not_found(_exc):
    return error_response("endpoint not found", "NOT_FOUND", 404)

@app.errorhandler(405)
def method_not_allowed(_exc):
    return error_response("method not allowed, use POST", "METHOD_NOT_ALLOWED", 405)

if __name__ == "__main__":
    port = int(os.environ.get("UNIT_PORT", "5005"))
    app.run(host="127.0.0.1", port=port)
