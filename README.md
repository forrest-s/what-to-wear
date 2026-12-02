# What To Wear

 A terminal app that suggests an outfit based on the weather. Enter the temperature and conditions, review your answers, and get a suggestion with an optional explanation of why each item was picked.
 
## Requirements

- Python 3.9 or higher
- `requests` (`pip install -r requirements.txt`)
- For "Use today's forecast": the [Weather Forecast microservice](https://github.com/danielslay86/MSC361-Weather) running on port 5001. Manual entry works without it.

## Running

1. Start the Weather Forecast microservice in its own terminal (from the MSC361-Weather repo):
```commandline
python app.py
```
2. From this repository's root:
```commandline
python main.py
```

Needs to be ran in a real terminal. Some IDE's run console (PyCharm) does not support clearing the screen.

## Example
 
```
------------------------------------------------------
  GET OUTFIT > Your outfit               Step 3 of 3
------------------------------------------------------
  For 45 °F and Rain:
 
  Top:        Long-sleeve shirt
  Bottom:     Jeans
  Outerwear:  Rain jacket
  Extras:     Waterproof shoes, umbrella
------------------------------------------------------
  [w] Why this outfit? (optional)
  [n] New suggestion   [b] Back to menu   [h] Help
------------------------------------------------------
  Enter choice:
```

## Using the app
 
1. **Main menu.** Choose `1` or `outfit` to get an outfit, `2` or `help` for help, `3` or `exit` to quit.
2. **Enter weather (Step 1 of 3).** Choose `1`/`forecast` or `2`/`manual`.
   - **Forecast:** pick a town (`1`-`6` or its name: Redmond, Bend, Sisters, Sunriver, Prineville, Madras). The app gets today's forecast from the Weather Forecast microservice. The temperature is the average of the day's high and low, and the summary sets the condition (snow → Snow; rain, drizzle or thunderstorms → Rain; anything else → Clear). If the service can't be reached, `m` switches to manual entry.
   - **Manual:** type a temperature in °F (-60 to 130), then pick a condition by number or name: `1`/`clear`/`c`, `2`/`rain`/`r`, `3`/`snow`/`s`, `4`/`windy`/`w`.
3. **Review (Step 2 of 3).** Check your answers. Forecast entries also show the town, summary, and high/low. `c` confirms, `e` re-enters them, `b` goes back to the menu.
4. **Your outfit (Step 3 of 3).** `w` shows why each item was picked, `n` starts a new suggestion, `b` goes back to the menu.
Input isn't case-sensitive, and extra spaces are ignored.

## Project structure
 
```
what-to-wear/
|-- main.py          # entry point: starts the menu, handles Ctrl+C
|-- wear/
    |-- __init__.py
    |-- menu.py      # main menu, navigation between screens, Why, Help, Exit
    |-- prompts.py   # input prompts and validation
    |-- outfit.py    # outfit rules (no input or printing)
    |-- weather.py   # forecast -> temperature and condition (no input or printing)
    |-- forecast_client.py  # Weather Forecast microservice client, from its README
    `-- display.py   # screen drawing (no input)
```
 
Each file has one job:
 
- **`menu.py`** decides which screen comes next and what `b` and `h` do.
- **`prompts.py`** asks questions and only returns valid answers or a navigation key (`b` / `h`).
- **`weather.py`** calls the Weather Forecast microservice and turns today's forecast into a temperature and condition.
- **`outfit.py`** turns a temperature and condition into an outfit. It has no `input()` or `print()`, so it can be tested on its own.
- **`display.py`** draws every screen in the same frame, so all screens share one layout.

## Program Flow

```commandline
main.menu()
`-- menu.run()                                  loops until exit is confirmed
    |-- menu.get_outfit()                       loops through steps 1-3
    |   |-- menu.get_weather()                  Step 1
    |   |   |-- prompts.choose_source()
    |   |   |-- menu.get_forecast_weather()     forecast
    |   |   |   |-- prompts.choose_location()
    |   |   |   `-- weather.todays_weather()
    |   |   |       `-- forecast_client.get_forecast()  -> microservice
    |   |   `-- prompts.enter_weather()         manual
    |   |       |-- prompts.ask_temperature()
    |   |       |   `-- prompts.parse_temperature()
    |   |       `-- prompts.ask_condition()
    |   |-- prompts.review()                    Step 2
    |   `-- menu.show_outfit()                  Step 3
    |       |-- outfit.suggest()
    |       |   `-- outfit.temp_range()
    |       `-- menu.show_why()
    |-- menu.show_help()                        can be called from steps 1-3
    `-- menu.confirm_exit()
```

## Functions

### `main.py`

| Function | Description                                              |
|----------|----------------------------------------------------------|
| `main()` | Starts `menu.run()` and exits on Ctrl+C or end of input. |
 
### `wear/menu.py`
 
| Function                       | Description                                                                                                                  |
|--------------------------------|------------------------------------------------------------------------------------------------------------------------------|
| `run()`                        | Main menu loop. Sends the user to Get outfit, Help, or Exit, and returns when exit is confirmed.                             |
| `get_outfit()`                 | Runs steps 1-3 in a loop. Handles `b`, `h`, edit, and new suggestion, and returns to the menu on `b`.                        |
| `get_weather()`                | Step 1. Routes to the forecast or manual entry. Returns `(temp, condition, forecast)`, `"b"`, or `"h"`.                      |
| `get_forecast_weather()`       | Asks for a town and gets today's forecast. Offers manual entry if the service fails.                                         |
| `show_outfit(temp, condition)` | Step 3. Shows the outfit and handles `w` (why this outfit) and `h` (help) . Returns `"n"` or `"b"` for get outfit to handle. |
| `show_why(reasons)`            | Shows which input caused each item                                                                                           |
| `show_help(back_label)`        | Shows the help screen. `back_label` says where `b` returns to.                                                               |
| `confirm_exit()`               | Asks "Are you sure?" and returns `True` on `y`.                                                                              |
 
### `wear/prompts.py`
 
| Function                             | Description                                                                                                                                      |
|--------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| `ask(prompt)`                        | Shows the prompt indented, returns the answer trimmed and lowercased.                                                                            |
| `choose(prompt, options, error_msg)` | Asks until the answer is in `options`. With a dictionary, returns the mapped value (`"1"` → `"outfit"`); with a list, returns the answer itself. |
| `parse_temperature(raw)`             | Returns the temperature as a float, or `None` if it isn't a number from -60 to 130.                                                              |
| `ask_temperature()`                  | Asks for the temperature until it's valid. Returns a float, `"b"`, or `"h"`.                                                                     |
| `ask_condition()`                    | Shows the condition list and asks until the answer is valid. Returns a condition name, `"b"`, or `"h"`.                                          |
| `choose_source()`                    | Step 1. Returns `"forecast"`, `"manual"`, `"b"`, or `"h"`.                                                                                       |
| `choose_location()`                  | Returns `(name, lat, lon)` for a preset town, `"b"`, or `"h"`.                                                                                   |
| `enter_weather()`                    | Step 1, manual. Returns `(temp, condition)`, `"b"`, or `"h"`.                                                                                    |
| `review(temp, condition, forecast)`  | Step 2. Shows forecast details when `forecast` is given. Returns `"c"`, `"e"`, `"b"`, or `"h"`.                                                  |
 
### `wear/outfit.py`
 
| Function                     | Description                                                                                                            |
|------------------------------|------------------------------------------------------------------------------------------------------------------------|
| `suggest(temp, condition)`   | Builds the outfit. Returns a dictionary with `top`, `bottom`, `outerwear`, `extras`, and `reasons` for the Why screen. |
| `temp_range(temp)`           | Returns the range name, label, and base outfit for a temperature.                                                      |
| `_add_extras(outfit, items)` | Adds extras not already in the outfit and returns the ones it added.                                                   |
 
### `wear/weather.py`

| Function                  | Description                                                                                       |
|---------------------------|---------------------------------------------------------------------------------------------------|
| `todays_weather(lat, lon)` | Gets today's forecast. Returns `((temp, condition, today), None)` or `(None, error)`.            |
| `day_temp(day)`           | Average of the day's high and low (or whichever exists).                                          |
| `to_condition(summary)`   | Maps a forecast summary (`"Light rain"`) to a condition (`"rain"`).                               |

### `wear/display.py`
 
| Function                                   | Description                                                                |
|--------------------------------------------|----------------------------------------------------------------------------|
| `screen(title, lines, action_lines, step)` | Clears the terminal and draws a full screen.                               |
| `clear()`                                  | Clears the terminal (`cls` on Windows, `clear` Mac/Linux).                 |
| `header(title, step)`                      | Draws the title bar, with "Step X of 3" on the right when `step` is given. |
| `body(lines)`                              | Prints content lines with standard indent.                                 |
| `actions(lines)`                           | Draws action bar between dividers.                                         |
| `error(*lines)`                            | Prints error lines prefixed with `!!!`.                                    |
| `fmt_temp(temp)`                           | Formats a temperature: `45.0` → `45 °F`.                                   |
 
## Constants
 
| Name                   | File         | Purpose                                                                       |
|------------------------|--------------|-------------------------------------------------------------------------------|
| `TEMP_MIN`, `TEMP_MAX` | `outfit.py`  | Valid temperature range (-60 to 130 °F), shared by the prompts and the rules. |
| `CONDITIONS`           | `outfit.py`  | Condition names. The order sets the menu numbers.                             |
| `TEMP_RANGES`          | `outfit.py`  | Upper bound, name, label, and base outfit for each range.                     |
| `LIGHT_OUTERWEAR`      | `outfit.py`  | Outerwear light enough to swap for weather gear.                              |
| `CONDITION_CHOICES`    | `prompts.py` | Maps `"2"` and `"rain"` to `"rain"`.                                          |
| `LOCATIONS`            | `weather.py` | Preset towns with latitude and longitude. The order sets the menu numbers.    |
| `SUMMARY_WORDS`        | `weather.py` | Words in a forecast summary and the condition each maps to.                   |
| `MENU_CHOICES`         | `menu.py`    | Maps `"1"` and `"outfit"` to `"outfit"`.                                      |
| `LINE`                 | `display.py` | The divider; its length sets the screen width (54).                           |