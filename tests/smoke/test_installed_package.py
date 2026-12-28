"""Infrastructure smoke test of the installed distribution, not coordinator behaviour."""

import json
import subprocess
import sys


def test_installed_package_imports_without_source_path(tmp_path):
    """Resolve the installed package without source-path injection."""
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            "import importlib.metadata as m, json, smart_city; "
            "print(json.dumps({'version': m.version('smart-city-sensor-coordinator'), "
            "'path': smart_city.__file__}))",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    installed = json.loads(result.stdout)
    assert installed["version"] == "0.0.0"
    assert "site-packages" in installed["path"]
    assert result.stderr == ""
