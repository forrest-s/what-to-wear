# What To Wear

A terminal app that suggests an outfit based on the weather. Get today's forecast for a town or airport weather station, or enter the temperature and conditions yourself, review your answers, and get a suggestion with an optional explanation of why each item was picked.

## Requirements

- Python 3.9 or higher
- `requests` (`pip install -r requirements.txt`)
- The four microservices below, cloned into the same folder as this repo. Each one is optional: if one isn't running, the app keeps working without that feature.

## Microservices

What To Wear uses one Small Pool and three Big Pool microservices. Each runs as its own program. What To Wear only talks to them with HTTP requests through the clients in `wear/clients/`.

| Microservice     | Repo                                                                                           | Port | What To Wear uses it for                             |
|------------------|------------------------------------------------------------------------------------------------|------|------------------------------------------------------|
| Weather Forecast | [MSC361-Weather](https://github.com/Danielslay86/MSC361-Weather)                               | 5001 | Today's high, low, and summary for a location        |
| Weather Icon     | [MSC361-Weather-Icon](https://github.com/Danielslay86/MSC361-Weather-Icon)                     | 5003 | ASCII weather icon on the outfit screen              |
| Unit Conversion  | [MSC361-Unit-Conversion](https://github.com/forrest-s/MSC361-Unit-Conversion)                  | 5005 | °C entry, and °C shown next to °F                    |
| Station Lookup   | [MSC361-Weather-Station-Lookup](https://github.com/Danielslay86/MSC361-Weather-Station-Lookup) | 5006 | Turns an airport station ID into a name and location |

If a microservice isn't running:

| Microservice down | What happens                                               |
|-------------------|------------------------------------------------------------|
| Weather Forecast  | Forecast option shows the error and offers manual entry    |
| Weather Icon      | Outfit screen shows without an icon                        |
| Unit Conversion   | Temperatures show in °F only, °C entry asks for °F instead |
| Station Lookup    | Station ID screen shows the error, preset towns still work |

## Running

Clone this repo and the four microservice repos into the same folder, and install each repo's `requirements.txt`:

```
what-to-wear-workspace/             # parent directory, any name works
|-- what-to-wear/
|-- MSC361-Weather/
|-- MSC361-Weather-Icon/
|-- MSC361-Unit-Conversion/
`-- MSC361-Weather-Station-Lookup/
```

Then run it one of three ways from this repo's root:

**One terminal.** Starts the microservices, shows which ones started, runs the app, and stops them when the app exits. If any fail to start, it asks before starting the app.
```commandline
python run_all.py
```

**Two terminals.** See each microservice's output while using the app.
```commandline
python start_microservices.py
```
```commandline
python main.py
```

**By hand.** Start each microservice from its own repo in its own terminal, then run `python main.py`. Station Lookup's default port is taken by another service, so start it on 5006:
```commandline
$env:PORT = "5006"; python app.py
```

Needs to be run in a real terminal. Some IDE run consoles (PyCharm) don't support clearing the screen.

## Example

```
------------------------------------------------------
  GET OUTFIT > Your outfit               Step 3 of 3
------------------------------------------------------
  For Redmond, OR:
  46 °F (8 °C) and Rain

      .--.
   .-(    ).
  (___.__)__)
    / / / /
   / / / /

  Top:        Long-sleeve shirt
  Bottom:     Jeans
  Outerwear:  Rain jacket
  Extras:     Waterproof shoes, umbrella
------------------------------------------------------
  [w] Why this outfit? (optional)
  [n] New suggestion  [b] Back to menu [h] Help
------------------------------------------------------
  Enter choice:
```

## Using the app

- **Forecast or manual.** Get today's forecast for a preset town or an airport station ID (option 7, e.g. `KRDM`), or enter the weather yourself.
- **Forecast weather.** The temperature is the average of the day's high and low. The summary sets the condition: snow means Snow; rain, drizzle or thunderstorms means Rain; anything else means Clear.
- **Celsius.** Add `c` to enter °C (e.g. `7c`). Temperatures show in both °F and °C.
- **Navigation.** `b` (back to menu) and `h` (help) work at every prompt. Input isn't case-sensitive.

## Project structure

```
what-to-wear/
|-- main.py                  # entry point: starts the menu, handles Ctrl+C
|-- run_all.py               # starts the microservices, then runs the app
|-- start_microservices.py   # starts the microservices with their output shown
|-- requirements.txt
`-- wear/
    |-- __init__.py
    |-- menu.py              # main menu, navigation between screens, Why, Help, Exit
    |-- prompts.py           # input prompts and validation
    |-- display.py           # screen drawing (no input)
    |-- outfit.py            # outfit rules (no input or printing)
    |-- weather.py           # forecast and station lookup -> location, temperature, condition
    |-- units.py             # °C entry and °F/°C display
    |-- icons.py             # picks a weather code and gets its icon
    `-- clients/             # one client per microservice, only these send requests
        |-- __init__.py
        |-- forecast_client.py
        |-- icon_client.py
        |-- station_client.py
        `-- unit_client.py
```

Each layer only calls the one below it:

| Layer                | Files                                             | Job                                                                                     |
|----------------------|---------------------------------------------------|-----------------------------------------------------------------------------------------|
| Screens              | `menu.py`, `prompts.py`, `display.py`             | What the user sees and types                                                            |
| App logic            | `outfit.py`, `weather.py`, `units.py`, `icons.py` | Turns input and service responses into what the screens need. No `input()` or `print()` |
| Microservice clients | `clients/*.py`                                    | Send the HTTP request and return `(data, None)` or `(None, error)`                      |

If a microservice changes its response, only its client and the app logic file that uses it need to change.

## Functions

### `main.py`

| Function | Description                                              |
|----------|----------------------------------------------------------|
| `main()` | Starts `menu.run()` and exits on Ctrl+C or end of input. |

### `run_all.py`

| Function                                | Description                                                                                                                                    |
|-----------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| `start_services()`                      | Starts each microservice, prints whether it started, already running, or didn't start, and returns the started processes and the failed names. |
| `start_service(folder, port, port_var)` | Starts one microservice in its own process with its port set.                                                                                  |
| `wait_until_ready(process, port)`       | Waits up to 10 seconds for the service to listen on its port.                                                                                  |
| `port_in_use(port)`                     | Checks if something is already listening on a port.                                                                                            |
| `ask_to_continue()`                     | Asks y/n whether to start the app when a microservice didn't start.                                                                            |
| `stop_services(processes)`              | Stops the microservices this script started.                                                                                                   |

### `start_microservices.py`

| Function                      | Description                                                     |
|-------------------------------|-----------------------------------------------------------------|
| `start_services()`            | Starts each microservice with its output shown in the terminal. |
| `show_output(label, process)` | Prints each line a microservice prints, labeled with its name.  |

### `wear/menu.py`

| Function                                  | Description                                                                                                         |
|-------------------------------------------|---------------------------------------------------------------------------------------------------------------------|
| `run()`                                   | Main menu loop. Sends the user to Get outfit, Help, or Exit, and returns when exit is confirmed.                    |
| `get_outfit()`                            | Runs steps 1-3 in a loop. Handles `b`, `h`, edit, and new suggestion, and returns to the menu on `b`.               |
| `get_weather()`                           | Step 1. Routes to the forecast or manual entry. Returns `(temp, condition, forecast)`, `"b"`, or `"h"`.             |
| `get_forecast_weather()`                  | Asks for a town or station ID and gets today's forecast. Offers manual entry if the forecast fails.                 |
| `get_station_location()`                  | Shows common station IDs and asks for one until it's found. Returns `(name, state, lat, lon)`, `"b"`, or `"h"`.     |
| `show_outfit(temp, condition, forecast)`  | Step 3. Shows the location, temperature, icon, and outfit, and handles `w` and `h`. Returns `"n"` or `"b"`.         |
| `show_why(reasons)`                       | Shows which input caused each item.                                                                                 |
| `show_help(back_label)`                   | Shows the help screen. `back_label` says where `b` returns to.                                                      |
| `confirm_exit()`                          | Asks "Are you sure?" and returns `True` on `y`.                                                                     |

### `wear/prompts.py`

| Function                             | Description                                                                                                                                            |
|--------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| `ask(prompt)`                        | Shows the prompt indented, returns the answer trimmed and lowercased.                                                                                  |
| `choose(prompt, options, error_msg)` | Asks until the answer is in `options`. With a dictionary, returns the mapped value (`"1"` returns `"outfit"`); with a list, returns the answer itself. |
| `choose_source()`                    | Step 1. Returns `"forecast"`, `"manual"`, `"b"`, or `"h"`.                                                                                             |
| `choose_location()`                  | Returns `(name, state, lat, lon)` for a preset town, `"station"`, `"b"`, or `"h"`.                                                                     |
| `ask_station()`                      | Asks for a station ID. Returns the ID, `"b"`, or `"h"`.                                                                                                |
| `enter_weather()`                    | Step 1, manual. Returns `(temp, condition)`, `"b"`, or `"h"`.                                                                                          |
| `parse_temperature(raw)`             | Accepts `45`, `45f`, or `7c`. Returns `(temp in °F, None)` or `(None, error message)`. °C is converted by the Unit Conversion microservice.            |
| `ask_temperature()`                  | Asks for the temperature until it's valid. Returns a float in °F, `"b"`, or `"h"`.                                                                     |
| `ask_condition()`                    | Shows the condition list and asks until the answer is valid. Returns a condition name, `"b"`, or `"h"`.                                                |
| `review(temp, condition, forecast)`  | Step 2. Shows forecast details when `forecast` is given. Returns `"c"`, `"e"`, `"b"`, or `"h"`.                                                        |

### `wear/outfit.py`

| Function                    | Description                                                                                                            |
|-----------------------------|------------------------------------------------------------------------------------------------------------------------|
| `suggest(temp, condition)`  | Builds the outfit. Returns a dictionary with `top`, `bottom`, `outerwear`, `extras`, and `reasons` for the Why screen. |
| `temp_range(temp)`          | Returns the range name, label, and base outfit for a temperature.                                                      |
| `add_extras(outfit, items)` | Adds extras not already in the outfit and returns the ones it added.                                                   |

### `wear/weather.py`

| Function                       | Description                                                                           |
|--------------------------------|---------------------------------------------------------------------------------------|
| `todays_weather(lat, lon)`     | Gets today's forecast. Returns `((temp, condition, today), None)` or `(None, error)`. |
| `station_location(station_id)` | Looks up a station ID. Returns `((name, state, lat, lon), None)` or `(None, error)`.  |
| `day_temp(day)`                | Average of the day's high and low (or whichever exists).                              |
| `to_condition(summary)`        | Maps a forecast summary (`"Light rain"`) to a condition (`"rain"`).                   |

### `wear/units.py`

| Function             | Description                                                     |
|----------------------|-----------------------------------------------------------------|
| `c_to_f(temp_c)`     | Converts °C to °F. Returns `None` if the service is down.       |
| `both_units(temp_f)` | Formats `45 °F (7 °C)`, or just `45 °F` if the service is down. |

### `wear/icons.py`

| Function                               | Description                                                                                   |
|----------------------------------------|-----------------------------------------------------------------------------------------------|
| `weather_code(condition, forecast)`    | Picks the WMO weather code from the forecast summary, or from the condition for manual entry. |
| `outfit_icon(condition, forecast)`     | Returns the icon lines, the local wind icon for windy, or `[]` if the service is down.        |

### `wear/display.py`

| Function                                   | Description                                                                |
|--------------------------------------------|----------------------------------------------------------------------------|
| `screen(title, lines, action_lines, step)` | Clears the terminal and draws a full screen.                               |
| `clear()`                                  | Clears the terminal (`cls` on Windows, `clear` Mac/Linux).                 |
| `header(title, step)`                      | Draws the title bar, with "Step X of 3" on the right when `step` is given. |
| `body(lines)`                              | Prints content lines with standard indent.                                 |
| `actions(lines)`                           | Draws action bar between dividers.                                         |
| `error(*lines)`                            | Prints error lines prefixed with `!!!`.                                    |
| `fmt_temp(temp)`                           | Formats a temperature: `45.0` becomes `45 °F`.                             |

### `wear/clients/`

Each client sends one kind of request and returns `(data, None)` or `(None, error message)`.

| Function                                        | File                 | Microservice     | Used by                                |
|-------------------------------------------------|----------------------|------------------|----------------------------------------|
| `get_forecast(lat, lon, units, days)`           | `forecast_client.py` | Weather Forecast | `weather.todays_weather()`             |
| `get_station(station_id)`                       | `station_client.py`  | Station Lookup   | `weather.station_location()`           |
| `convert(unit_type, value, from_unit, to_unit)` | `unit_client.py`     | Unit Conversion  | `units.c_to_f()`, `units.both_units()` |
| `get_icon(code)`                                | `icon_client.py`     | Weather Icon     | `icons.outfit_icon()`                  |

## Constants

| Name                       | File         | Purpose                                                                            |
|----------------------------|--------------|------------------------------------------------------------------------------------|
| `TEMP_MIN`, `TEMP_MAX`     | `outfit.py`  | Valid temperature range (-60 to 130 °F), shared by the prompts and the rules.      |
| `TEMP_MIN_C`, `TEMP_MAX_C` | `outfit.py`  | Valid °C range (-51 to 54), rounded in to stay inside the °F range.                |
| `CONDITIONS`               | `outfit.py`  | Condition names. The order sets the menu numbers.                                  |
| `TEMP_RANGES`              | `outfit.py`  | Upper bound, name, label, and base outfit for each range.                          |
| `LIGHT_OUTERWEAR`          | `outfit.py`  | Outerwear light enough to swap for weather gear.                                   |
| `CONDITION_CHOICES`        | `prompts.py` | Maps `"2"` and `"rain"` to `"rain"`.                                               |
| `LOCATION_CHOICES`         | `prompts.py` | Maps `"1"` and `"redmond"` to a town, and `"7"` to the station option.             |
| `menu_choices`             | `menu.py`    | Maps `"1"` and `"outfit"` to `"outfit"`.                                           |
| `LOCATIONS`                | `weather.py` | Preset towns with state, latitude, and longitude. The order sets the menu numbers. |
| `COMMON_STATIONS`          | `weather.py` | Station IDs listed on the station ID screen.                                       |
| `SUMMARY_WORDS`            | `weather.py` | Words in a forecast summary and the condition each maps to.                        |
| `SUMMARY_CODES`            | `icons.py`   | Forecast summary to WMO weather code, for the icon.                                |
| `CONDITION_CODES`          | `icons.py`   | Manual condition to WMO weather code. Windy has none.                              |
| `WINDY_ART`                | `icons.py`   | Local wind icon, since wind has no WMO code.                                       |
| `SERVICES`                 | `run_all.py` | Name, repo folder, and port for each microservice.                                 |
| `LINE`                     | `display.py` | The divider; its length sets the screen width (54).                                |
