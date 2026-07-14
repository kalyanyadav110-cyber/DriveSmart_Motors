#!/usr/bin/env python3
"""Start the DriveSmart Streamlit app on the first free port from 8501 upward."""

from __future__ import annotations

import socket
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STREAMLIT_BIN = ROOT / "venv" / "bin" / "streamlit"
START_PORT = 8501
END_PORT = 8510
LOG_FILE = ROOT / "streamlit.log"


def port_is_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        return sock.connect_ex(("127.0.0.1", port)) != 0


def pick_port() -> int:
    for port in range(START_PORT, END_PORT + 1):
        if port_is_free(port):
            return port
    raise RuntimeError(f"No free port found between {START_PORT} and {END_PORT}.")


def main() -> int:
    port = pick_port()
    print(f"Starting Streamlit on port {port}")
    sys.stdout.flush()
    command = [
        str(STREAMLIT_BIN),
        "run",
        str(ROOT / "app.py"),
        "--server.headless",
        "true",
        "--server.port",
        str(port),
    ]
    with LOG_FILE.open("a", encoding="utf-8") as log_file:
        process = subprocess.Popen(
            command,
            stdout=log_file,
            stderr=log_file,
            start_new_session=True,
        )
    print(f"Streamlit detached with pid {process.pid}; logs: {LOG_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())