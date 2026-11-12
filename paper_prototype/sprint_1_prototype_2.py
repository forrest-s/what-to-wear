"""What To Wear - Sprint 1 prototype.

Prints each screen with hardcoded values. No real logic.
Press Enter to advance
"""
import os

LINE = "-" * 54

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
        for line in actions:
            print(f"  {line}")
    if prompt:
        print(f"  {prompt}")
    if message:
        for line in message:
            print(f"  ! {line}")
    print(LINE)

MENU_BODY = [
    "Get an outfit suggestion based on the weather,",
    "so you don't have to guess what to wear.",
    "",
    "[1] Get outfit",
    "[2] Help (optional: how the app works)",
    "[3] Exit",
]

ENTRY_INTRO = [
    "Steps: 1) Enter weather  2) Review  3) Get outfit",
    "2 quick questions. You can review and edit your",
    "answers before getting a suggestion.",
    "",
]

CONDITIONS = [
    "Conditions:",
    "  [1] Clear",
    "  [2] Rain",
    "  [3] Snow",
    "  [4] Windy",
]

ENTRY_ACTIONS = ["Type b (back to menu) or h (help) at any prompt."]

SCREENS = [
    ("Main menu", lambda: frame(
        "WHAT TO WEAR",
        MENU_BODY,
        prompt="Enter number or name (e.g. 1 or outfit): 1")),

    ("Main menu - invalid choice", lambda: frame(
        "WHAT TO WEAR",
        MENU_BODY,
        prompt="Enter number or name (e.g. 1 or outfit): 7",
        message=["Please enter 1-3 or a name (outfit, help, exit)."])),

    ("Manual entry", lambda: frame(
        "GET OUTFIT > Enter weather              Step 1 of 3",
        ENTRY_INTRO
        + ["Temperature (°F, -60 to 130): 45", ""]
        + CONDITIONS
        + ["Enter number or name (e.g. 2 or rain): 2"],
        actions=ENTRY_ACTIONS)),

    ("Manual entry - temperature out of range", lambda: frame(
        "GET OUTFIT > Enter weather              Step 1 of 3",
        ENTRY_INTRO
        + ["Temperature (°F, -60 to 130): 200",
           "! Temperature must be between -60 and 130.",
           "! Not sure? Type h for help."],
        actions=ENTRY_ACTIONS)),

    ("Review input", lambda: frame(
        "GET OUTFIT > Review                     Step 2 of 3",
        ["Check your answers. Nothing happens until",
         "you confirm.",
         "",
         "Temperature: 45 °F",
         "Conditions:  Rain"],
        actions=["[c] Confirm   [e] Edit   [b] Back to menu"],
        prompt="Enter choice: c")),

    ("Outfit suggestion", lambda: frame(
        "GET OUTFIT > Your outfit                Step 3 of 3",
        ["For 45 °F and Rain:",
         "",
         "Top:        Long-sleeve shirt",
         "Bottom:     Jeans",
         "Outerwear:  Rain jacket",
         "Extras:     Waterproof shoes, umbrella"],
        actions=["[w] Why this outfit? (optional)",
                 "[n] New suggestion   [b] Back to menu"],
        prompt="Enter choice: w")),

    ("Why this outfit", lambda: frame(
        "GET OUTFIT > Your outfit > Why",
        ["Long-sleeve shirt, jeans: 45 °F is in the",
         "  cool range (40-55 °F).",
         "Rain jacket, waterproof shoes, umbrella:",
         "  Rain was selected."],
        actions=["[b] Back to outfit"],
        prompt="Enter choice: b")),

    ("Help", lambda: frame(
        "HELP",
        ["1. Choose 'Get outfit' (or type 1).",
         "2. Enter the temperature and conditions.",
         "3. Review, edit if needed, then confirm.",
         "Type b at any prompt to go back to the menu."],
        actions=["[b] Back to menu"],
        prompt="Enter choice: b")),

    ("Confirm exit", lambda: frame(
        "EXIT",
        ["Are you sure you want to quit?",
         "Nothing is saved, so you'll start fresh next time."],
        actions=["[y] Yes   [n] No"],
        prompt="Enter choice: y")),
]

def main():
    for i, (name, show) in enumerate(SCREENS, start=1):
        clear()
        show()
        input()
    clear()


if __name__ == "__main__":
    main()