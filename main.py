import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


PROJECT_DIR = Path(__file__).resolve().parent
DASHBOARD_SCRIPT = PROJECT_DIR / "dashboard" / "app.py"


def stop_process(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Start live network monitoring and its dashboard."
    )
    parser.add_argument(
        "--interface",
        default=os.environ.get("DDOS_INTERFACE", "wlp4s0"),
        help="Network interface to monitor (default: %(default)s)",
    )
    args = parser.parse_args()

    capture_command = [
        sys.executable,
        "-m",
        "capture.sniffer",
        "--interface",
        args.interface,
    ]

    if hasattr(os, "geteuid") and os.geteuid() != 0:
        sudo = shutil.which("sudo")
        if sudo is None:
            parser.error("Packet capture needs root privileges; install/use sudo.")
        print("Authenticating for packet capture...")
        subprocess.run([sudo, "-v"], check=True)
        capture_command = [sudo, "-E", *capture_command]

    dashboard_command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(DASHBOARD_SCRIPT),
    ]

    capture_process = None
    dashboard_process = None

    try:
        capture_process = subprocess.Popen(capture_command, cwd=PROJECT_DIR)
        dashboard_process = subprocess.Popen(dashboard_command, cwd=PROJECT_DIR)
        print("Detection is running. Dashboard: http://localhost:8501")
        print("Press Ctrl+C to stop both services.")

        while True:
            if capture_process.poll() is not None:
                raise RuntimeError("Packet capture stopped unexpectedly.")
            if dashboard_process.poll() is not None:
                raise RuntimeError("The dashboard stopped unexpectedly.")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping detection and dashboard...")
    finally:
        if dashboard_process is not None:
            stop_process(dashboard_process)
        if capture_process is not None:
            stop_process(capture_process)


if __name__ == "__main__":
    main()