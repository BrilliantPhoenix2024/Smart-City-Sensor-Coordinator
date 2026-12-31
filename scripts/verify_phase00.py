"""Run applicable Phase 00 checks and preserve exact command evidence."""

import argparse
import importlib.metadata
import json
import os
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path

from evidence_privacy import public_record, public_text
from pytest_environment import prepare_pytest_environment
from record_command import record

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() and any(output.iterdir()):
        parser.error("choose a new evidence directory; do not overwrite previous runs")
    output.mkdir(parents=True, exist_ok=True)
    if sys.prefix == sys.base_prefix or sys.version_info[:2] != (3, 13):
        parser.error("run from an isolated Python 3.13 virtual environment")
    environment = {
        "captured_utc": datetime.now(UTC).isoformat(),
        "user_timezone": "Asia/Tehran",
        "python": sys.version,
        "executable": sys.executable,
        "prefix": sys.prefix,
        "base_prefix": sys.base_prefix,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "packages": sorted(
            (
                {"name": d.metadata["Name"], "version": d.version}
                for d in importlib.metadata.distributions()
            ),
            key=lambda d: d["name"].lower(),
        ),
    }
    public_record(environment, output / "environment.json")
    commands = {
        "pytest": [sys.executable, "-m", "pytest", "--junitxml", str(output / "pytest.xml")],
        "ruff-lint": [sys.executable, "-m", "ruff", "check", "."],
        "ruff-format": [sys.executable, "-m", "ruff", "format", "--check", "."],
        "pip-check": [sys.executable, "-m", "pip", "check"],
        "repository-check": [sys.executable, "scripts/check_repository.py"],
        "git-whitespace": [
            "git",
            "-c",
            "core.fsmonitor=false",
            "--git-dir=.git",
            "--work-tree=.",
            "diff",
            "--check",
        ],
    }
    results = {}
    for name, command in commands.items():
        environment = (
            prepare_pytest_environment(output / "pytest-temporary-root.json")
            if name == "pytest"
            else None
        )
        if environment is not None:
            cache = Path(environment["PYTEST_DEBUG_TEMPROOT"]) / "pytest-cache"
            command = [*command, "-o", f"cache_dir={cache}"]
        results[name] = record(command, output / f"{name}.json", cwd=ROOT, env=environment)
        if name == "pytest" and (output / "pytest.xml").exists():
            public_text((output / "pytest.xml").read_bytes(), output / "pytest.xml")
    (output / "summary.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return int(any(results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
