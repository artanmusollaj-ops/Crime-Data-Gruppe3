"""Dashboard-to-console mapping context contract (runs actual JavaScript)."""
import shutil
import subprocess
from pathlib import Path

import pytest


def test_mapping_handoff_contract():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is required for the frontend contract test")
    script = Path(__file__).with_suffix(".mjs")
    subprocess.run([node, str(script)], check=True, capture_output=True, text=True)
