"""
Outfit rules: temperature + condition -> outfit.
"""
# min/max temp ranges
TEMP_MIN = -60
TEMP_MAX = 130
# celsius min/max, rounded in to stay inside fahrenheit min/max
TEMP_MIN_C = -51
TEMP_MAX_C = 54

# weather conditions to choose from
CONDITIONS = ["clear", "rain", "snow", "windy"]

# temperature ranges with outfit suggestions
TEMP_RANGES = [
    (20, "freezing", "below 20 °F", {
        "top": "Thermal base layer and sweater",
        "bottom": "Insulated pants",
        "outerwear": "Heavy winter coat",
        "extras": ["hat", "gloves", "scarf"],
    }),
    (40, "cold", "20-39 °F", {
        "top": "Sweater",
        "bottom": "Jeans",
        "outerwear": "Winter coat",
        "extras": ["hat", "gloves"],
    }),
    (56, "cool", "40-55 °F", {
        "top": "Long-sleeve shirt",
        "bottom": "Jeans",
        "outerwear": "Light jacket",
        "extras": [],
    }),
    (71, "mild", "56-70 °F", {
        "top": "T-shirt",
        "bottom": "Jeans or chinos",
        "outerwear": None,
        "extras": [],
    }),
    (86, "warm", "71-85 °F", {
        "top": "T-shirt",
        "bottom": "Shorts",
        "outerwear": None,
        "extras": ["sunglasses"],
    }),
    (TEMP_MAX + 1, "hot", "86 °F and up", {
        "top": "Light T-shirt or tank top",
        "bottom": "Shorts",
        "outerwear": None,
        "extras": ["sunglasses", "water bottle"],
    }),
]

# outerwear that light enough to swap for weather gear, none is no jacket
# winter coats are left alone
LIGHT_OUTERWEAR = (None, "Light jacket")

def temp_range(temp):
    """Return (name, label, base outfit) for a temperature in fahrenheit.
    """
    for upper, name, label, base in TEMP_RANGES:
        if temp < upper:
            return name, label, base
    raise ValueError(f"no range for {temp}")

def suggest(temp, condition):
    """Build an outfit.

    Returns a dict with keys top, bottom, outerwear (str or None),
    extras (list of str), and reasons (list of (items, reason) tuples)
    for the "Why this outfit?" screen.
    """
    # handle edge cases and raise errors
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition: {condition}")
    if not TEMP_MIN <= temp <= TEMP_MAX:
        raise ValueError(f"temperature out of range: {temp}")

    name, label, base = temp_range(temp)
    # create dict of outfit
    outfit = {
        "top": base["top"],
        "bottom": base["bottom"],
        "outerwear": base["outerwear"],
        "extras": list(base["extras"]),
    }

    # update outfit with the input condition
    changed = []
    if condition == "rain":
        if outfit["outerwear"] in LIGHT_OUTERWEAR:
            outfit["outerwear"] = "Rain jacket"
            changed.append("Rain jacket")
        changed += add_extras(outfit, ["waterproof shoes", "umbrella"])
    elif condition == "snow":
        if outfit["outerwear"] in LIGHT_OUTERWEAR:
            outfit["outerwear"] = "Insulated jacket"
            changed.append("Insulated jacket")
        changed += add_extras(outfit, ["snow boots", "gloves"])
    elif condition == "windy":
        if outfit["outerwear"] in LIGHT_OUTERWEAR:
            outfit["outerwear"] = "Windbreaker"
            changed.append("Windbreaker")

    # build the why lines, credit temperature only for base items condition didnt replace
    temp_items = [outfit["top"], outfit["bottom"].lower()]
    if base["outerwear"] and outfit["outerwear"] == base["outerwear"]:
        temp_items.append(base["outerwear"].lower())
    temp_items += base["extras"]

    # each reason pairs the items with what caused them
    reasons = [(", ".join(temp_items),
                f"{temp:g} °F is in the {name} range ({label}).")]
    if changed:
        # capitalize first letter
        changed[0] = changed[0][0].upper() + changed[0][1:]
        reasons.append((", ".join(changed),
                        f"{condition.capitalize()} was selected."))
    # add a reasons key
    outfit["reasons"] = reasons
    return outfit

def add_extras(outfit, items):
    """Append items not already in extras; return the ones added."""
    added = [i for i in items if i not in outfit["extras"]]
    outfit["extras"] += added
    return added