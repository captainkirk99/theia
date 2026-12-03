# Author: Edward Hartnett, Intelligent Data Design, Inc.
#
# Tests for the no-op theia-server entry point.

import signal
import subprocess
import sys
import time
from pathlib import Path

SERVER = str(Path(sys.executable).parent / "theia-server")


def test_version():
    result = subprocess.run([SERVER, "--version"],
                            capture_output=True, text=True)
    assert result.returncode == 0
    assert "0.1.0" in result.stdout


def test_starts_and_stops_on_sigterm():
    proc = subprocess.Popen([SERVER],
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    time.sleep(1)
    assert proc.poll() is None, "server exited before SIGTERM"
    proc.send_signal(signal.SIGTERM)
    _, stderr = proc.communicate(timeout=10)
    assert proc.returncode == 0


def test_help():
    result = subprocess.run([SERVER, "--help"],
                            capture_output=True, text=True)
    assert result.returncode == 0
