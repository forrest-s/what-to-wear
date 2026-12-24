"""
Starts the microservices What To Wear uses and shows their output in this
terminal, each line labeled with its service. Ctrl+C stops them all.
Run: python start_microservices.py   (then python main.py in a second terminal)
"""
import os
import subprocess
import sys
import threading
from pathlib import Path

# folder that holds the microservices
SERVICES_DIR = Path(__file__).resolve().parent / "services"

# (label, folder, environment variables for its port)
SERVICES = [
    ("forecast", "forecast", {"PORT": "5001"}),
    ("icon", "icon", {"PORT": "5003"}),
    ("units", "units", {"UNIT_PORT": "5005"}),
    ("station", "stations", {"PORT": "5006"}),
    ("zip", "zipcodes", {"PORT": "5007"}),
]

def show_output(label, process):
    """Print each line the service prints, labeled with its name."""
    for line in process.stdout:
        print(f"[{label:<8}] {line}", end="")

def start_services():
    """Start each microservice in its own process. Return the processes."""
    processes = []
    for label, folder, ports in SERVICES:
        path = SERVICES_DIR / folder
        # skip any service that isn't there
        if not (path / "app.py").exists():
            print(f"[{label:<8}] skipped, {path / 'app.py'} not found")
            continue
        # -u so output shows right away, stderr merged in since flask logs there
        process = subprocess.Popen(
            [sys.executable, "-u", "app.py"], cwd=path,
            env={**os.environ, **ports},
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        # read its output in the background so they all show at once
        threading.Thread(target=show_output, args=(label, process),
                         daemon=True).start()
        processes.append(process)
    return processes

if __name__ == "__main__":
    processes = start_services()
    print("Microservices running. Press Ctrl+C to stop them.")
    try:
        # wait here until Ctrl+C or every service exits
        for process in processes:
            process.wait()
    except KeyboardInterrupt:
        pass
    # stop every service that was started
    finally:
        for process in processes:
            process.terminate()
        print("Stopped.")