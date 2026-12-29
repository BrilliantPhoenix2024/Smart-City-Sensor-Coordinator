"""Shared real loopback broker fixture; no service/global broker is modified."""

import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def broker(tmp_path):
    executable = os.environ.get("MOSQUITTO_BIN") or shutil.which("mosquitto")
    if not executable:
        pytest.fail("Actual Mosquitto required: set MOSQUITTO_BIN; no broker test was executed")
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]
    config = (ROOT / "infrastructure/mosquitto.conf").read_text(encoding="utf-8")
    path = tmp_path / "mosquitto.conf"
    path.write_text(config.replace("listener 1883 ", f"listener {port} "), encoding="utf-8")
    with (tmp_path / "broker.log").open("w") as log:
        process = subprocess.Popen(
            [executable, "-c", str(path)],
            stdout=log,
            stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        try:
            deadline = time.monotonic() + 5
            while True:
                if process.poll() is not None:
                    pytest.fail("Owned broker exited before readiness")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                        break
                except OSError:
                    if time.monotonic() >= deadline:
                        pytest.fail("Owned broker startup deadline exceeded")
                    time.sleep(0.02)
            yield port, process
        finally:
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)
            assert process.poll() is not None
            with socket.socket() as probe:
                probe.settimeout(0.5)
                assert probe.connect_ex(("127.0.0.1", port)) != 0
