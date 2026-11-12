"""
Screen drawing helpers. No input(), only printing to the terminal.
"""
import os

LINE = "-" * 54

def clear():
    """Clear the terminal"""
    # windows uses "cls", macOS/Linux use "clear".
    os.system("cls" if os.name == "nt" else "clear")

def header(title, step=None):
    """Print the top bar: title on the left, 'Step X of 3' on the right."""
    print(LINE)
    if step:
        right = f"Step {step} of 3"
        print(f"  {title:<{len(LINE) - len(right) - 4}}{right}")
    else:
        print(f"  {title}")
    print(LINE)

def body(lines):
    """Print content lines with standard 2-space indent."""
    for line in lines:
        print(f"  {line}")

def actions(lines):
    """Print action bar (the [b] Back / [c] Confirm line) between dividers."""
    print(LINE)
    for line in lines:
        print(f"  {line}")
    print(LINE)

def error(*lines):
    """Print error lines prefixed with '!!!'."""
    for line in lines:
        print(f"  !!! {line}")

def screen(title, lines, action_lines=None, step=None):
    """Clear and draw a full screen. The caller asks for input afterward."""
    clear()
    header(title, step)
    body(lines)
    if action_lines:
        actions(action_lines)
    else:
        print(LINE)

def fmt_temp(temp):
    """45.0 -> '45 °F', 45.5 -> '45.5 °F'."""
    return f"{temp:g} °F"