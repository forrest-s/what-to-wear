"""
Starts the microservices What To Wear uses and shows their output in this
terminal, each line labeled with its service. Ctrl+C stops them all.
Run: python start_services.py   (then python main.py in a second terminal)
"""
import os
import subprocess
import sys
import threading
from pathlib import Path

# folder that holds what-to-wear and all the microservice repos
REPOS = Path(__file__).resolve().parent.parent

# (label, repo folder, environment variables for its port)
SERVICES = [
    ("forecast", "MSC361-Weather", {"FORECAST_PORT": "5001"}),
    ("icon", "MSC361-Weather-Icon", {"PORT": "5003"}),
    ("units", "MSC361-Unit-Conversion", {"UNIT_PORT": "5005"}),
    ("station", "MSC361-Weather-Station-Lookup", {"PORT": "5006"}),
]

def show_output(label, process):
    """Print each line the service prints, labeled with its name."""
    for line in process.stdout:
        print(f"[{label:<8}] {line}", end="")

def start_services():
    """Start each microservice in its own process. Return the processes."""
    processes = []
    for label, folder, ports in SERVICES:
        path = REPOS / folder
        # skip any repo that isn't cloned
        if not (path / "app.py").exists():
            print(f"[{label:<8}] skipped, {path / 'app.py'} not found")
            continue
        # -u so output shows right away, stderr merged in since flask logs there
        process = subprocess.Popen(
            [sys.executable, "-u", "app.py"], cwd=path,
            env={**os.environ, **ports},
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True)
        # read its output in the background so all four show at once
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