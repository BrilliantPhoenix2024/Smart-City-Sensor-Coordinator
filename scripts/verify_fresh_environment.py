"""Evidence a new Phase 00 venv without reusing or modifying prior environments."""

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from evidence_privacy import public_record, sanitize
from record_command import record

ROOT = Path(__file__).resolve().parents[1]


def wheel_evidence():
    receipts = json.loads((ROOT / "evidence/phase00/dependency_sources.json").read_text())
    lock = (ROOT / "requirements-dev.lock").read_text()
    hashes = {}
    current = None
    for line in lock.splitlines():
        match = re.match(r"^([A-Za-z0-9_.-]+)==([^\s]+)", line)
        if match:
            current = (re.sub(r"[-_.]+", "-", match[1]).lower(), match[2])
            hashes[current] = set()
        elif current and "--hash=sha256:" in line:
            hashes[current].add(line.split("--hash=sha256:", 1)[1].split()[0])
    result = []
    for package in receipts["packages"]:
        key = (re.sub(r"[-_.]+", "-", package["name"]).lower(), package["version"])
        path = ROOT / ".cache/lock-wheels" / package["downloaded_wheel"]
        observed = hashlib.sha256(path.read_bytes()).hexdigest()
        valid = (
            observed == package["sha256"]
            and observed in package["allowed_wheel_hashes"]
            and observed in hashes.get(key, set())
        )
        result.append(
            {
                "name": key[0],
                "version": key[1],
                "wheel": path.name,
                "sha256": observed,
                "matches_source_receipt_and_lock": valid,
            }
        )
    valid = len(result) == len(hashes) and all(
        row["matches_source_receipt_and_lock"] for row in result
    )
    print(
        json.dumps(
            {
                "recorded_utc": datetime.now(UTC).isoformat(),
                "wheels": result,
                "all_valid": valid,
                "scope": "Recorded official metadata and unchanged lock",
            },
            indent=2,
        )
    )
    return int(not valid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--wheel-check", action="store_true")
    args = parser.parse_args()
    if args.wheel_check:
        return wheel_evidence()
    if args.output is None:
        parser.error("--output is required")
    output = args.output.resolve()
    if output.exists():
        parser.error("evidence output must be a new path; preserve earlier records")
    if sys.version_info[:2] != (3, 13) or sys.prefix != sys.base_prefix:
        parser.error("invoke with the base Python 3.13 interpreter")
    output.mkdir(parents=True)
    target = ROOT / f".venv-phase00-c00-02-{uuid4().hex}"
    plan = {
        "recorded_utc": datetime.now(UTC).isoformat(),
        "target": str(target),
        "base_executable": sys.executable,
        "unique_name_source": "uuid4",
        "reuse_or_clear": False,
    }
    public_record(plan, output / "plan.json")
    results = {}

    def step(name, command):
        code = record(command, output / f"{name}.json", cwd=ROOT)
        results[name] = code
        (output / "step_status.json").write_text(
            json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
        if code:
            raise SystemExit(
                f"Stopped at {name}: exit {code}; no dependency/lock correction attempted"
            )

    preflight = (
        "import json,os,platform,sys; from pathlib import Path; "
        "from datetime import datetime,timezone; "
        f"target=Path({str(target)!r}); absent=not os.path.lexists(target); "
        "print(json.dumps({'recorded_utc':datetime.now(timezone.utc).isoformat(),"
        "'os':platform.platform(),'python':sys.version,'base_executable':sys.executable,"
        "'target':str(target),'target_exists':not absent,'target_absent':absent},indent=2)); "
        "raise SystemExit(0 if absent else 1)"
    )
    step("01-target-absent", [sys.executable, "-c", preflight])
    step("02-create-venv", [sys.executable, "-m", "venv", str(target)])
    python = str(target / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    identity = (
        "import json,sys; from pathlib import Path; "
        f"expected=Path({str(target)!r}).resolve(); "
        "cfg=(expected/'pyvenv.cfg').read_text(); "
        "isolated=Path(sys.prefix).resolve()==expected and sys.prefix!=sys.base_prefix "
        "and 'include-system-site-packages = false' in cfg "
        "and sys.version_info[:2]==(3,13); "
        "print(json.dumps({'executable':sys.executable,'prefix':sys.prefix,"
        "'base_prefix':sys.base_prefix,'python':sys.version,'venv_config':cfg,"
        "'isolation_verified':isolated},indent=2)); raise SystemExit(0 if isolated else 1)"
    )
    step("03-interpreter-isolation", [python, "-I", "-c", identity])
    step("04-wheel-hashes", [sys.executable, str(Path(__file__).resolve()), "--wheel-check"])
    step(
        "05-install-locked-tools",
        [
            python,
            "-m",
            "pip",
            "install",
            "--no-index",
            "--find-links",
            ".cache/lock-wheels",
            "--only-binary=:all:",
            "--require-hashes",
            "-r",
            "requirements-dev.lock",
        ],
    )
    step(
        "06-install-project",
        [python, "-m", "pip", "install", "--no-index", "--no-build-isolation", "--no-deps", "."],
    )
    step(
        "07-phase00-suite",
        [python, "scripts/verify_phase00.py", "--output", str(output / "checks")],
    )
    print(sanitize(f"Fresh environment fully recorded: {target}")[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
