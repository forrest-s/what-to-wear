"""
Weather Icon microservice. Returns ASCII art for a WMO weather code.
Run: python app.py   (port 5003, or set PORT)
"""
import os

from flask import Flask, jsonify, request

app = Flask(__name__)

# every icon is 5 lines, padded to the same width
WIDTH = 13

SMALL_CLOUD = [
    r"     ___",
    r"  __(   )__",
    r" (_________)",
]

ICONS = {
    "sun": [
        r"    \ | /",
        r"     ___",
        r" -- (   ) --",
        r"     ---",
        r"    / | \ ",
    ],
    "partly-cloudy": [
        r"  \ | /",
        r" -- O ___",
        r"  __(    )__",
        r" (          )",
        r"  ----------",
    ],
    "cloud": [
        r"",
        r"     ____",
        r"  __(    )__",
        r" (          )",
        r"  ----------",
    ],
    "fog": [
        r" ~~~~~~~~~",
        r"   ~~~~~~~~~",
        r" ~~~~~~~~~",
        r"   ~~~~~~~~~",
        r" ~~~~~~~~~",
    ],
    "drizzle": SMALL_CLOUD + [
        r"   .   .   .",
        r"     .   .",
    ],
    "rain": SMALL_CLOUD + [
        r"   | | | |",
        r"  | | | |",
    ],
    "snow": SMALL_CLOUD + [
        r"   *  *  *",
        r"  *  *  *",
    ],
    "thunderstorm": SMALL_CLOUD + [
        r"  |  /_  |",
        r"  |   /  |",
    ],
}

# icon -> the WMO codes that use it
CODES = {
    "sun": [0, 1],
    "partly-cloudy": [2],
    "cloud": [3],
    "fog": [45, 48],
    "drizzle": [51, 53, 55, 56, 57],
    "rain": [61, 63, 65, 66, 67, 80, 81, 82],
    "snow": [71, 73, 75, 77, 85, 86],
    "thunderstorm": [95, 96, 99],
}
NAME_FOR_CODE = {code: name for name, codes in CODES.items() for code in codes}

def fail(status, code, message):
    return jsonify(code=code, message=message), status

@app.get("/icon")
def icon():
    code = request.args.get("code", type=int)
    if code is None:
        return fail(400, "BAD_REQUEST", "code must be a whole number")
    name = NAME_FOR_CODE.get(code)
    if name is None:
        return fail(404, "NOT_FOUND", f"no icon for weather code {code}")
    return jsonify(code=code, name=name,
                   art=[line.ljust(WIDTH) for line in ICONS[name]])

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5003)))
