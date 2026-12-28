#!/bin/sh
# What one visitor runs in the browser terminal: the app and nothing else.
# Started by wear-web.service, from the top folder of the repo.
LIMIT="${SESSION_LIMIT:-20m}"

# ctrl+c should end the app, not this script
trap ':' INT

timeout --foreground "$LIMIT" .venv/bin/python main.py
if [ $? -eq 124 ]; then
    clear
    echo "This demo session reached its time limit."
fi

# ttyd reconnects by itself after an error, which would let a forgotten tab
# hold a place forever. Exiting with 0 makes it wait for the visitor instead.
exit 0
