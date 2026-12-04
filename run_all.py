"""
Starts the microservices What To Wear uses, shows which ones started,
runs the app, then stops them. Only starts and stops them, all requests
still go through wear/clients.
Run: python run_all.py
"""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

from wear import display

# folder that holds what-to-wear and all the microservice repos
REPOS = Path(__file__).resolve().parent.parent

# (name, repo folder, port, environment variable that sets the port)
SERVICES = [
    ("Weather Forecast", "MSC361-Weather", 5001, "FORECAST_PORT"),
    ("Weather Icon", "MSC361-Weather-Icon", 5003, "PORT"),
    ("Unit Conversion", "MSC361-Unit-Conversion", 5005, "UNIT_PORT"),
    ("Station Lookup", "MSC361-Weather-Station-Lookup", 5006, "PORT"),
]

# how long to wait for each service to start listening
START_TIMEOUT = 10

def port_in_use(port):
    """Return True if something is already listening on the port."""
    # only opens a connection to see if the port is taken, sends nothing
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0

def start_service(folder, port, port_var):
    """Start one microservice in its own process. Return (process, None),
    or (None, reason) if it couldn't be started."""
    path = REPOS / folder
    # repo isn't cloned or isn't where we expect
    if not (path / "app.py").exists():
        return None, "app.py not found"
    # same python as this script, port set through the environment,
    # output hidden so it doesn't draw over the app's screens
    process = subprocess.Popen(
        [sys.executable, "app.py"], cwd=path,
        env={**os.environ, port_var: str(port)},
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL)
    return process, None

def wait_until_ready(process, port):
    """Return None once the service is listening on its port, or the
    reason it didn't start."""
    deadline = time.monotonic() + START_TIMEOUT
    while time.monotonic() < deadline:
        # process quit, usually a missing package or the port is taken
        if process.poll() is not None:
            return "it exited (missing packages or port in use?)"
        # only opens a connection to see if the port is listening, sends nothing
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return None
        except OSError:
            time.sleep(0.2)
    return f"not listening on port {port} after {START_TIMEOUT}s"

def start_services():
    """Start every microservice and print whether each one started.
    Return the running processes."""
    display.clear()
    print("Starting microservices...\n")

    # start them all first so they boot at the same time
    started = []
    for name, folder, port, port_var in SERVICES:
        # already running, like one started by hand, nothing to start
        if port_in_use(port):
            started.append((name, port, None, "running"))
            continue
        process, error = start_service(folder, port, port_var)
        started.append((name, port, process, error))

    # then check each one and print the result
    # running is what this script started and has to stop, working counts all that work
    running, failed = [], []
    working = 0
    for name, port, process, error in started:
        # was already running before this script, count it but don't stop it later
        if error == "running":
            print(f"  {name:<18} already running on port {port}")
            working += 1
            continue
        if error is None:
            error = wait_until_ready(process, port)
        if error is None:
            print(f"  {name:<18} started on port {port}")
            running.append(process)
            working += 1
        else:
            print(f"  {name:<18} did not start: {error}")
            failed.append(name)
            # stop anything half started
            if process:
                process.terminate()

    # summary line
    print()
    if not failed:
        print(f"All {len(SERVICES)} microservices started. Starting What To Wear...")
        # pause so the results can be read before the app clears the screen
        time.sleep(5)
    else:
        print(f"{working} of {len(SERVICES)} microservices started, "
              f"{len(failed)} did not start:")
        # each failed service on own line
        for name in failed:
            print(f"  {name}")

    return running, failed

def ask_to_continue():
    """Ask if the app should start without every microservice. Return True for y."""
    print("Features that need them won't work.")
    while True:
        answer = input("Start What To Wear anyway? (y/n): ").strip().lower()
        if answer in ("y", "n"):
            return answer == "y"
        print("Please enter y or n.")

def stop_services(processes):
    """Stop every microservice that was started."""
    for process in processes:
        process.terminate()

if __name__ == "__main__":
    processes, failed = start_services()
    try:
        # when any failed, let the user decide whether to start the app
        if failed and not ask_to_continue():
            print("Stopping microservices. Goodbye.")
        else:
            from main import main
            main()
    # ctrl+c at the y/n prompt
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")
    # stop the services even if the app crashes
    finally:
        stop_services(processes)