# What To Wear

 A terminal app that suggests an outfit based on the weather. Enter the temperature and conditions, review your answers, and get a suggestion with an optional explanation of why each item was picked.
 
## Requirements

- Python 3.9 or higher

## Running

From the repository root:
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
2. **Enter weather (Step 1 of 3).** Type a temperature in °F (-60 to 130), then pick a condition by number or name: `1`/`clear`/`c`, `2`/`rain`/`r`, `3`/`snow`/`s`, `4`/`windy`/`w`.
3. **Review (Step 2 of 3).** Check your answers. `c` confirms, `e` re-enters them, `b` goes back to the menu.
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
    `-- display.py   # screen drawing (no input)
```
 
Each file has one job:
 
- **`menu.py`** decides which screen comes next and what `b` and `h` do.
- **`prompts.py`** asks questions and only returns valid answers or a navigation key (`b` / `h`).
- **`outfit.py`** turns a temperature and condition into an outfit. It has no `input()` or `print()`, so it can be tested on its own.
- **`display.py`** draws every screen in the same frame, so all screens share one layout.

## Program Flow

```commandline
main.menu()
`-- menu.run()                                  loops until exit is confirmed
    |-- menu.get_outfit()                       loops through steps 1-3
    |   |-- prompts.enter_weather()             Step 1
    |   |   |-- prompts.ask_temperature()
    |   |   |   `-- prompts.parse_temperature()
    |   |   `-- prompts.ask_condition()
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
| `enter_weather()`                    | Step 1. Returns `(temp, condition)`, `"b"`, or `"h"`.                                                                                            |
| `review(temp, condition)`            | Step 2. Returns `"c"`, `"e"`, `"b"`, or `"h"`.                                                                                                   |
 
### `wear/outfit.py`
 
| Function                     | Description                                                                                                            |
|------------------------------|------------------------------------------------------------------------------------------------------------------------|
| `suggest(temp, condition)`   | Builds the outfit. Returns a dictionary with `top`, `bottom`, `outerwear`, `extras`, and `reasons` for the Why screen. |
| `temp_range(temp)`           | Returns the range name, label, and base outfit for a temperature.                                                      |
| `_add_extras(outfit, items)` | Adds extras not already in the outfit and returns the ones it added.                                                   |
 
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
| `MENU_CHOICES`         | `menu.py`    | Maps `"1"` and `"outfit"` to `"outfit"`.                                      |
| `LINE`                 | `display.py` | The divider; its length sets the screen width (54).                           |