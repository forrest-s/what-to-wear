"""
Input prompts and validation.
"""
from wear import display
from wear.outfit import CONDITIONS, TEMP_MAX, TEMP_MIN

# b (back to menu) and h (help) are available to enter on every screen
NAV = ("b", "h")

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


def parse_temperature(raw):
    """Return the temperature as a float, or None if it's not valid."""
    # convert input number to a float
    try:
        temp = float(raw)
    except ValueError:
        return None
    # check to see if temp is in range
    if not TEMP_MIN <= temp <= TEMP_MAX:
        return None
    return temp

def ask_temperature():
    """User manually enter temp in fahrenheit. Return a float or b/h."""
    while True:
        # user manually enters temperature
        raw = ask(f"Temperature (°F, {TEMP_MIN} to {TEMP_MAX}): ")
        # when user enters help or back to menu return input
        if raw in NAV:
            return raw
        # get temp to a float
        temp = parse_temperature(raw)
        if temp is not None:
            return temp
        # when temp is None display error message
        display.error(f"Temperature must be between {TEMP_MIN} and {TEMP_MAX}.",
                      "Not sure? Type h for help.")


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


def review(temp, condition):
    """
    Step 2. Review outfit. Select to either confirm, edit, back to menu
    or help.
    """
    display.screen("GET OUTFIT > Review",
                   ["Check your answers. Nothing happens until",
                    "you confirm.",
                    "",
                    f"Temperature: {display.fmt_temp(temp)}",
                    f"Conditions:  {condition.capitalize()}"],
                   ["[c] Confirm   [e] Edit   [b] Back to menu [h] Help"],
                   step=2)
    return choose("Enter choice: ", ["c", "e", "b", "h"],
                  "Please enter c, e, b or h.")