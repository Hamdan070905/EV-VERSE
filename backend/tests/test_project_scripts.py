
import subprocess
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]

TEST_SCRIPTS = [
    "test_ev.py",
    "test_scenarios.py",
    "test_battery.py",
    "test_regenerative_braking.py",
    "test_battery_protection.py",
    "test_driving_scenarios.py",
    "test_diagnostics.py",
    "test_thermal.py",
    "test_thermal_integration.py",
]


@pytest.mark.parametrize("script", TEST_SCRIPTS)
def test_project_script(script):
    script_path = BACKEND_DIR / script

    assert script_path.exists(), f"Missing test script: {script}"

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
        timeout=180
    )

    assert result.returncode == 0, (
        f"\nScript failed: {script}\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}"
    )
