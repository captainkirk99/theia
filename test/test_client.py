# Author: Edward Hartnett, Intelligent Data Design, Inc.
#
# Tests for the no-op theia-client entry point.

import subprocess
import sys
from pathlib import Path

CLIENT = str(Path(sys.executable).parent / "theia-client")


def test_help():
    result = subprocess.run([CLIENT, "--help"],
                            capture_output=True, text=True)
    assert result.returncode == 0


def test_send_with_envelope_flags():
    result = subprocess.run(
        [CLIENT, "send",
         "--product-type", "dopplergram", "--product-version", "1",
         "--station", "ml", "--instrument", "dopplergraph",
         "--obs-time", "2026-12-03T14:22:00Z", "--quality", "good",
         "dummy.fits"],
        capture_output=True, text=True)
    assert result.returncode == 0
    assert "dopplergram" in result.stdout


def test_send_with_manifest():
    result = subprocess.run(
        [CLIENT, "send", "--manifest", "delivery.json",
         "--dir", "/outgoing/products"],
        capture_output=True, text=True)
    assert result.returncode == 0
    assert "delivery.json" in result.stdout


def test_send_missing_args_fails():
    result = subprocess.run([CLIENT, "send"],
                            capture_output=True, text=True)
    assert result.returncode != 0


def test_send_flags_without_files_fails():
    result = subprocess.run(
        [CLIENT, "send",
         "--product-type", "dopplergram", "--product-version", "1",
         "--station", "ml", "--instrument", "dopplergraph",
         "--obs-time", "2026-12-03T14:22:00Z", "--quality", "good"],
        capture_output=True, text=True)
    assert result.returncode != 0
