"""What To Wear - Sprint 1 prototype.

Prints each screen with hardcoded values. No real logic.
Run: python prototype.py
"""
import os

LINE = "-" * 50


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def frame(header, body, actions=None, prompt=None, message=None):
    print(LINE)
    print(f"  {header}")
    print(LINE)
    for line in body:
        print(f"  {line}")
    if actions:
        print(LINE)
        print(f"  {actions}")
    if prompt:
        print(f"  {prompt}")
    if message:
        print(f"  ! {message}")
    print(LINE)


SCREENS = [
    ("Main menu", lambda: frame(
        "WHAT TO WEAR",
        ["Get an outfit suggestion based on the weather.", "",
         "[1] Get outfit", "[2] Help", "[3] Exit"],
        prompt="Enter choice: 1")),

    ("Main menu - invalid choice", lambda: frame(
        "WHAT TO WEAR",
        ["Get an outfit suggestion based on the weather.", "",
         "[1] Get outfit", "[2] Help", "[3] Exit"],
        prompt="Enter choice: 7",
        message="Please enter 1, 2, or 3.")),

    ("Manual entry", lambda: frame(
        "GET OUTFIT > Enter weather            Step 1 of 2",
        ["Temperature (°F, -60 to 130): 45", "",
         "Conditions:",
         "  [1] Clear  [2] Rain  [3] Snow  [4] Windy",
         "Choose one: 2"],
        actions="[b] Back to menu   [h] Help")),

    ("Manual entry - temperature out of range", lambda: frame(
        "GET OUTFIT > Enter weather            Step 1 of 2",
        ["Temperature (°F, -60 to 130): 200"],
        actions="[b] Back to menu   [h] Help",
        message="Temperature must be between -60 and 130.")),

    ("Review input", lambda: frame(
        "GET OUTFIT > Review                   Step 2 of 2",
        ["Temperature: 45 °F", "Conditions:  Rain"],
        actions="[c] Confirm   [e] Edit   [b] Back to menu",
        prompt="Enter choice: c")),

    ("Outfit suggestion", lambda: frame(
        "YOUR OUTFIT",
        ["For 45 °F and Rain:", "",
         "Top:        Long-sleeve shirt",
         "Bottom:     Jeans",
         "Outerwear:  Rain jacket",
         "Extras:     Waterproof shoes, umbrella"],
        actions="[n] New suggestion   [b] Back to menu")),

    ("Help", lambda: frame(
        "HELP",
        ["Choose 'Get outfit', enter the temperature and",
         "conditions, then confirm to see what to wear.",
         "You can edit your input before confirming.",
         "Type 'b' on any screen to return to the menu."],
        actions="[b] Back to menu")),

    ("Confirm exit", lambda: frame(
        "EXIT",
        ["Are you sure you want to quit?"],
        actions="[y] Yes   [n] No")),
]


def main():
    for i, (name, show) in enumerate(SCREENS, start=1):
        clear()
        show()
        input()
    clear()


if __name__ == "__main__":
    main()