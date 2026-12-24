"""
Main Menu, navigation between screens
"""
import textwrap

from wear import display, icons, outfit, prompts, units, weather

# screen width minus the two space indent
WIDTH = len(display.LINE) - 4

# front page screen
menu_body = [
    "Get an outfit suggestion based on the weather,",
    "so you don't have to guess what to wear.",
    "",
    "[1] Get outfit",
    "[2] Help",
    "[3] Exit"
]

# all menu choices, with number or words for entry
menu_choices = {
    "1": "outfit", "outfit": "outfit", "o": "outfit",
    "2": "help", "help": "help", "h": "help",
    "3": "exit", "exit": "exit", "e": "exit"
}

def run():
    """
    Main loop, returns when user confirms exit.
    """
    while True:
        # show menu, get users input
        display.screen("WHAT TO WEAR", menu_body)
        choice = prompts.choose(
            "Enter number or name (e.g. 1 or outfit): ", menu_choices,
            "Please enter 1-3 or a name (outfit, help, exit).")
        # get outfit when chosen
        if choice == "outfit":
            get_outfit()
        # show help screen
        elif choice == "help":
            show_help("Back to menu")
        # exit
        elif confirm_exit():
            display.clear()
            return

def get_outfit():
    """Steps 1-3 for getting outfit. Returns when the user goes back to the menu."""
    while True:
        # Step 1: get weather from the forecast or enter it manually
        result = get_weather()
        # b for go back to main menu
        if result == "b":
            return
        # h for help, after help, go back to enter weather and not main screen
        if result == "h":
            show_help("Back to entering weather")
            continue

        temp, condition, forecast = result

        # Step 2: review inputs
        while True:
            choice = prompts.review(temp, condition, forecast)
            # all other options besides h leaves the loop and handled below
            if choice != "h":
                break
            # h for show help, then come back to review with the same answers
            show_help("Back to review")
        # b for go back
        if choice == "b":
            return
        # e for edit, start loop over
        if choice == "e":
            continue

        # Step 3: show outfit. b back to main menu, return to run()
        if show_outfit(temp, condition, forecast) == "b":
            return

        # "n" (new suggestion) loops back to step 1

def get_weather():
    """Step 1. Return (temp, condition, forecast) or b/h. forecast is None
    for manual entry."""
    source = prompts.choose_source()
    if source == "forecast":
        # returns weather, b/h, or "manual" if the forecast failed
        source = get_forecast_weather()
    if source == "manual":
        result = prompts.enter_weather()
        if result in prompts.NAV:
            return result
        temp, condition = result
        return temp, condition, None
    return source

def get_forecast_weather():
    """Ask for a town, station ID or ZIP code and fetch today's forecast. Return
    (temp, condition, forecast), b/h, or "manual" when the forecast fails
    and the user chooses to enter the weather instead."""
    location = prompts.choose_location()
    # station ID instead of a preset town
    if location == "station":
        location = get_station_location()
    # or a ZIP code
    elif location == "zip":
        location = get_zip_location()
    if location in prompts.NAV:
        return location
    name, state, lat, lon = location
    place = weather.place_name(name, state)

    display.screen("GET OUTFIT > Forecast",
                   textwrap.wrap(f"Getting today's forecast for {place}", WIDTH)
                   + [f"({lat:.2f}, {lon:.2f})..."], step=1)
    result, error = weather.todays_weather(lat, lon)
    if result:
        temp, condition, today = result
        return temp, condition, {
            "location": place,
            "lat": lat,
            "lon": lon,
            "summary": today["summary"],
            "high": today["high"],
            "low": today["low"],
            "weather_code": today.get("weather_code")}

    # forecast failed, show why and offer manual entry
    display.screen("GET OUTFIT > Forecast unavailable",
                   ["Couldn't get the forecast:"]
                   + textwrap.wrap(error, WIDTH)
                   + ["", "You can enter the weather yourself instead."],
                   ["[m] Enter manually  [b] Back to menu  [h] Help"],
                   step=1)
    return prompts.choose("Enter choice: ",
                          {"m": "manual", "b": "b", "h": "h"},
                          "Please enter m, b or h.")

def show_outfit(temp, condition, forecast=None):
    """Step 3. Returns n for new suggestion or b for back to menu.
    forecast is None for manual entry, or the forecast dict with the town."""

    # get outfit results and show results in template lines
    results = outfit.suggest(temp, condition)
    weather_line = f"{units.both_units(temp)} and {condition.capitalize()}"
    # when forecast used instead of manual entry, location gets own line
    if forecast:
        lines = textwrap.wrap(f"For {forecast['location']}:", WIDTH) + [weather_line]
    # manual entry stays with one line
    else:
        lines = [f"For {weather_line}:"]

    # weather icon under the temp and condition, none when the service is down
    art = icons.outfit_icon(condition, forecast)
    if art:
        lines += [""] + art

    lines += [
        "",
        f"Top:        {results['top']}",
        f"Bottom:     {results['bottom']}",
        f"Outerwear:  {results['outerwear'] or 'None needed'}"
    ]
    # when there are extras add them onto the lines
    if results['extras']:
        extras = ', '.join(results['extras'])
        lines.append(f"Extras:     {extras[0].upper() + extras[1:]}")

    # loop through the results, w will show the why, any other choice
    # will exit loop and return to get_outfit()
    while True:
        display.screen("GET OUTFIT > Your outfit", lines,
                       ["[w] Why this outfit? (optional)",
                        "[n] New suggestion  [b] Back to menu [h] Help"],
                       step=3)
        choice = prompts.choose("Enter choice: ", ['w', 'n', 'b', 'h'],
                                "Please enter w, n, b or h.")
        # w for show reasons why this outfit
        if choice == "w":
            show_why(results['reasons'])
        # h for show help, then back to outfit
        elif choice == "h":
            show_help('Back to outfit')
        # return n for new suggestion or b for back to menu, get_outfit() navigates
        else:
            return choice

def show_why(reasons):
    """Explain why the outfit was suggested based upon what was inputted."""

    # set up display for the reasons, add indents/textwrap for consistent formatting
    lines = []
    for items, reason in reasons:
        lines += textwrap.wrap(f'{items}:', WIDTH)
        lines += textwrap.wrap(reason, WIDTH, initial_indent='  ',
                               subsequent_indent='  ')
    display.screen("GET OUTFIT > Your outfit > Why", lines,
                   ['[b] Back to outfit'])
    prompts.choose("Enter choice: ", ['b'], "Please enter b.")

def show_help(back_label):
    """Show the help screen."""
    display.screen("HELP",
                   ["1. Choose 'Get outfit' (or type 1).",
                    "2. Use today's forecast for a place, or enter",
                    "   the temperature and conditions yourself.",
                    "3. Review, edit if needed, then confirm.",
                    "Type b at any prompt to go back to the menu.",
                    "",
                    "Weather data by Open-Meteo.com"],
                   [f"[b] {back_label}"])
    prompts.choose("Enter choice: ", ['b'], "Please enter b.")

def confirm_exit():
    """Confirm users wants to exit program, return True to exit."""
    display.screen("EXIT",
                   ["are you sure you want to quit?",
                    "Nothing is saved, so you'll start fresh next time."],
                   ["[y] Yes  [n] No"])
    return prompts.choose("Enter choice: ", ['y', 'n'],
                          "Please enter y or n.") == "y"

def get_station_location():
    """Ask for a station ID until it's found. Return (name, state, lat, lon)
    like a preset town, or b/h. The state can be None."""
    # common stations in two columns so the list fits the screen
    station_lines = [f"{sid} {place}" for sid, place in weather.COMMON_STATIONS]
    columns = [f"{left:<24}{right}"
               for left, right in zip(station_lines[::2], station_lines[1::2])]
    display.screen("GET OUTFIT > Station ID",
                   ["Enter an airport weather station ID.",
                    "Common stations:", ""] + columns,
                   prompts.ENTRY_ACTIONS, step=1)
    while True:
        station_id = prompts.ask_station()
        # when user enters help or back to menu return input
        if station_id in prompts.NAV:
            return station_id
        location, error = weather.station_location(station_id)
        # found, same shape as a preset town
        if location:
            return location
        # not found or service down, show why and ask again, wrapped to fit
        display.error(*textwrap.wrap(error, WIDTH - 4), "Type b to go back.")

def get_zip_location():
    """Ask for a ZIP code until it's found. Return (name, state, lat, lon)
    like a preset town, or b/h."""
    display.screen("GET OUTFIT > ZIP code", ["Enter a US ZIP code."],
                   prompts.ENTRY_ACTIONS, step=1)
    while True:
        zip_code = prompts.ask_zip()
        # when user enters help or back to menu return input
        if zip_code in prompts.NAV:
            return zip_code
        location, error = weather.zip_location(zip_code)
        # found, same shape as a preset town
        if location:
            return location
        # not found or service down, show why and ask again, wrapped to fit
        display.error(*textwrap.wrap(error, WIDTH - 4), "Type b to go back.")
