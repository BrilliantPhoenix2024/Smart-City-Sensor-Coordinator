"""Run the complete infrastructure suite in a cache-free, byte-verified source export."""

import argparse
import json
import os
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

from evidence_privacy import candidate, public_record, public_text, sha256
from pytest_environment import prepare_pytest_environment
from record_command import record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() or output.with_suffix(".command.json").exists():
        parser.error("choose a new evidence path; preserve earlier records")
    if sys.prefix == sys.base_prefix or sys.version_info[:2] != (3, 13):
        parser.error("run from an isolated Python 3.13 environment")

    files = candidate()
    container = Path(tempfile.mkdtemp(prefix="smartcity-clean-checkout-"))
    checkout = container / "checkout"
    absent = not os.path.lexists(checkout)
    precondition = {
        "recorded_utc": datetime.now(UTC).isoformat(),
        "target": str(checkout),
        "target_absent": absent,
        "cache_parent": str(checkout / ".cache"),
        "cache_parent_absent": not os.path.lexists(checkout / ".cache"),
        "verification": "os.path.lexists before exclusive checkout creation",
        "exit_code": 0 if absent else 1,
    }
    public_record(precondition, output.with_suffix(".precondition.json"))
    if not absent:
        return 1
    checkout.mkdir()
    inventory = {name: sha256(data) for name, data in sorted(files.items())}
    for name, data in files.items():
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts or ".git" in relative.parts:
            raise ValueError("unsafe export path")
        target = checkout / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    exported = {
        path.relative_to(checkout).as_posix(): sha256(path.read_bytes())
        for path in checkout.rglob("*")
        if path.is_file()
    }
    verified = exported == inventory and not os.path.lexists(checkout / ".cache")
    public_record(
        {
            "recorded_utc": datetime.now(UTC).isoformat(),
            "cache_parent_absent_after_export": not os.path.lexists(checkout / ".cache"),
            "source_export_byte_identical": exported == inventory,
            "source_files": len(inventory),
            "inventory_sha256": sha256(json.dumps(inventory, sort_keys=True).encode()),
            "exit_code": 0 if verified else 1,
        },
        output.with_suffix(".export.json"),
    )
    if not verified:
        return 1
    xml = container / "pytest.xml"
    environment = prepare_pytest_environment(output.with_suffix(".temporary-root.json"))
    code = record(
        [sys.executable, "-m", "pytest", "--junitxml", str(xml)],
        output.with_suffix(".command.json"),
        cwd=checkout,
        env=environment,
    )
    counts = {}
    if xml.exists():
        suites = ElementTree.parse(xml).getroot().findall("testsuite")
        counts = {
            key: sum(int(suite.get(key, "0")) for suite in suites)
            for key in ("tests", "failures", "errors", "skipped")
        }
        counts["passed"] = (
            counts["tests"] - counts["failures"] - counts["errors"] - counts["skipped"]
        )
        public_text(xml.read_bytes(), output.with_suffix(".xml"))
    public_record(
        {
            "recorded_utc": datetime.now(UTC).isoformat(),
            "method": "Byte-verified Git-eligible export without Git metadata or ignored state",
            "cache_parent_absent_before_pytest": verified,
            "export_verified": exported == inventory,
            "source_files": len(inventory),
            "python": sys.version,
            "isolated_environment": sys.prefix != sys.base_prefix,
            "pytest_exit_code": code,
            "controlled_temporary_root_override": "PYTEST_DEBUG_TEMPROOT for pytest child only",
            "counts": counts,
            "limitation": "Fresh source export reuses the installed isolated interpreter and tools",
            "retention": "Unique temporary export retained; existing caches/evidence never deleted",
        },
        output,
    )
    print(json.dumps({"clean_checkout_pytest_exit_code": code, "counts": counts}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
