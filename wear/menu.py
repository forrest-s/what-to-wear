"""
Main Menu, navigation between screens
"""

import textwrap

from wear import display, outfit, prompts

WIDTH = len(display.LINE) - 4 # two space indent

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
        # Step 1: enter weather manually
        result = prompts.enter_weather()
        # b for go back to main menu
        if result == "b":
            return
        # h for help, after help, go back to enter weather and not main screen
        if result == "h":
            show_help("Back to entering weather")
            continue

        temp, condition = result

        # Step 2: review inputs
        while True:
            choice = prompts.review(temp, condition)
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
        if show_outfit(temp, condition) == "b":
            return

        # "n" (new suggestion) loops back to step 1

def show_outfit(temp, condition):
    """Step 3. Returns n for new suggestion or b for back to menu."""

    # get outfit results and show results in template lines
    results = outfit.suggest(temp, condition)
    lines = [
        f"For {display.fmt_temp(temp)} and {condition.capitalize()}:",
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
                    "2. Enter the temperature and conditions.",
                    "3. Review, edit if needed, then confirm.",
                    "Type b at any prompt to go back to the menu."],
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