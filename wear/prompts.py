"""
Input prompts and validation.
"""
import textwrap

from wear import display, units
from wear.outfit import CONDITIONS, TEMP_MAX, TEMP_MIN, TEMP_MAX_C, TEMP_MIN_C
from wear.weather import LOCATIONS

# screen width minus the two space indent
WIDTH = len(display.LINE) - 4

# b (back to menu) and h (help) are available to enter on every screen
NAV = ("b", "h")

# forecast or manual entry, b/h map to themselves
SOURCE_CHOICES = {
    "1": "forecast", "forecast": "forecast", "f": "forecast",
    "2": "manual", "manual": "manual", "m": "manual",
    "b": "b", "h": "h",
}

# location lookup: "1" or "redmond" -> ("Redmond", lat, lon), b/h map to themselves
LOCATION_CHOICES = {"b": "b", "h": "h"}
for i, location in enumerate(LOCATIONS, 1):
    LOCATION_CHOICES[str(i)] = location
    LOCATION_CHOICES[location[0].lower()] = location
# station ID and ZIP code options come after the towns
STATION_NUMBER = str(len(LOCATIONS) + 1)
LOCATION_CHOICES[STATION_NUMBER] = "station"
LOCATION_CHOICES["station"] = "station"
ZIP_NUMBER = str(len(LOCATIONS) + 2)
LOCATION_CHOICES[ZIP_NUMBER] = "zip"
LOCATION_CHOICES["zip"] = "zip"

# get outfit entry
ENTRY_INTRO = [
    "Steps: 1) Enter weather  2) Review  3) Get outfit",
    "2 quick questions. You can review and edit your",
    "answers before getting a suggestion.",
]

ENTRY_ACTIONS = ["Type b (back to menu) or h (help) at any prompt."]

# create lookup dictionary for condition choices, create three options
CONDITION_CHOICES = {}
for i, name in enumerate(CONDITIONS, 1):
    CONDITION_CHOICES[str(i)] = name        # 2     -> rain
    CONDITION_CHOICES[name] = name          # rain  -> rain
    CONDITION_CHOICES[name[0]] = name       # r     -> rain

def ask(prompt):
    """Shows the prompt indented for consistent formatting and return
    the answer with spaces trimmed and lowercase."""

    return input(f"  {prompt}").strip().lower()

def choose(prompt, options, error_msg):
    """Loop that shows the prompt question, shows error message if
    prompt is not an option. Continues until correct option inputted.
    """
    while True:
        answer = ask(prompt)
        if answer in options:
            # return mapped dict answer or just answer if not a dict
            return options[answer] if isinstance(options, dict) else answer
        # show error message if answer is not in options.
        display.error(error_msg)

# shown when the temperature isn't valid
RANGE_ERROR = (f"Enter {TEMP_MIN} to {TEMP_MAX} °F, "
               f"or {TEMP_MIN_C} to {TEMP_MAX_C} °C (e.g. 7c).")

def parse_temperature(raw):
    """Return (temp in °F, None), or (None, error message) if it's not valid.
    Accepts 45, 45f or 7c. °C is converted by the unit conversion service."""
    # split off an F or C on the end, no letter means °F
    raw = raw.replace("°", "").replace(" ", "")
    unit = "f"
    if raw[-1:] in ("f", "c"):
        unit = raw[-1]
        raw = raw[:-1]

    # convert input number to a float
    try:
        temp = float(raw)
    except ValueError:
        return None, RANGE_ERROR

    # °C, check its own range first, then convert with the service
    if unit == "c":
        if not TEMP_MIN_C <= temp <= TEMP_MAX_C:
            return None, f"Celsius must be between {TEMP_MIN_C} and {TEMP_MAX_C} °C."
        temp = units.c_to_f(temp)
        if temp is None:
            return None, "°C needs the unit converter running. Enter °F instead."

    # check to see if temp is in range
    if not TEMP_MIN <= temp <= TEMP_MAX:
        return None, f"Fahrenheit must be between {TEMP_MIN} and {TEMP_MAX} °F."
    return temp, None

def ask_temperature():
    """User manually enter temp, °F or °C. Return a float in °F or b/h."""
    while True:
        # user manually enters temperature, show both ranges
        raw = ask(f"Temperature ({TEMP_MIN} to {TEMP_MAX} °F, "
                  f"{TEMP_MIN_C} to {TEMP_MAX_C} °C): ")
        # when user enters help or back to menu return input
        if raw in NAV:
            return raw
        # get temp in °F
        temp, error = parse_temperature(raw)
        if temp is not None:
            return temp
        # show why it wasn't valid
        display.error(error, "Add c for Celsius (e.g. 7c). Type h for help.")

def ask_condition():
    """User enters a condition from the condition list."""
    # blank line, format Conditions underneath with numbers next to conditions
    print()
    display.body(["Conditions:"]
                 + [f"  [{i}] {name.capitalize()}"
                    for i, name in enumerate(CONDITIONS, 1)])
    # get user input for condition
    while True:
        raw = ask("Enter number or name (e.g. 2 or rain): ")
        # when user enters help or back to menu return input
        if raw in NAV:
            return raw
        if raw in CONDITION_CHOICES:
            return CONDITION_CHOICES[raw]
        # when condition is not one of the condition choices display error message
        display.error("Please enter 1-4 or a name (clear, rain, snow, windy).",
                      "Not sure? Type h for help.")

def choose_source():
    """Step 1. Return "forecast", "manual", or b/h."""
    display.screen("GET OUTFIT > Enter weather",
                   ["Steps: 1) Enter weather  2) Review  3) Get outfit",
                    "",
                    "[1] Use today's forecast",
                    "[2] Enter weather manually"],
                   ENTRY_ACTIONS, step=1)
    return choose("Enter number or name (e.g. 1 or forecast): ",
                  SOURCE_CHOICES,
                  "Please enter 1-2 or a name (forecast, manual).")

def choose_location():
    """Step 1, forecast. Return (name, state, lat, lon), "station", "zip",
    or b/h."""
    display.screen("GET OUTFIT > Forecast location",
                   ["Which town's forecast?", ""]
                   + [f"[{i}] {name}, {state}"
                      for i, (name, state, _, _) in enumerate(LOCATIONS, 1)]
                   + [f"[{STATION_NUMBER}] Enter a station ID (e.g. KRDM)",
                      f"[{ZIP_NUMBER}] Enter a ZIP code (e.g. 97756)"],
                   ENTRY_ACTIONS, step=1)
    return choose("Enter number or name (e.g. 1 or redmond): ",
                  LOCATION_CHOICES,
                  f"Please enter 1-{ZIP_NUMBER} or a town name.")

def enter_weather():
    """Step 1. Return (temp, condition), or b/h."""
    # format display for enter weather
    display.screen("GET OUTFIT > Enter weather", ENTRY_INTRO,
                   ENTRY_ACTIONS, step=1)
    # get the user to enter weather
    temp = ask_temperature()
    # when user enters help or back to menu return input
    if temp in NAV:
        return temp
    # get the user to enter the condition
    condition = ask_condition()
    # when user enters help or back to menu return input
    if condition in NAV:
        return condition
    # return the temp and condition
    return temp, condition

def review(temp, condition, forecast=None):
    """
    Step 2. Review outfit. Select to either confirm, edit, back to menu
    or help. forecast is None for manual entry, or a dict with location,
    summary, high and low when the weather came from the forecast.
    """
    lines = ["Check your answers. Nothing happens until",
             "you confirm.",
             ""]
    # show where forecast numbers came from
    if forecast:
        # high or low can be None, show ? instead
        high, low = (t if t is not None else "?"
                     for t in (forecast["high"], forecast["low"]))
        # long station names wrap under the label, coordinates get their own line
        place = textwrap.wrap(forecast["location"], WIDTH - 13)
        lines += [f"Location:    {place[0]}"]
        lines += [f"             {line}" for line in place[1:]]
        lines += [f"             ({forecast['lat']:.2f}, {forecast['lon']:.2f})",
                  f"Forecast:    {forecast['summary']}, {high}/{low} °F",
                  "             (temperature is the average)",
                  ""]
    lines += [f"Temperature: {units.both_units(temp)}",
              f"Conditions:  {condition.capitalize()}"]
    display.screen("GET OUTFIT > Review", lines,
                   ["[c] Confirm   [e] Edit   [b] Back to menu [h] Help"],
                   step=2)
    return choose("Enter choice: ", ["c", "e", "b", "h"],
                  "Please enter c, e, b or h.")

def ask_station():
    """Return the station ID typed, or b/h."""
    return ask("Station ID (4 characters, e.g. krdm): ")

def ask_zip():
    """Return the ZIP code typed, or b/h."""
    return ask("ZIP code (5 digits, e.g. 97756): ")
