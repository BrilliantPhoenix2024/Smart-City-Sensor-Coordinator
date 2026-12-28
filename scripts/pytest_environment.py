"""Provide a unique, probed pytest temporary root through child-process environment only."""

import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from evidence_privacy import public_record


def prepare_pytest_environment(evidence):
    """Retain preconditions/probe evidence and return an environment copy; never change ACLs."""
    root = Path(tempfile.gettempdir()) / f"smartcity-pytest-{uuid4().hex}"
    inherited = os.environ.get("PYTEST_DEBUG_TEMPROOT")
    absent = not os.path.lexists(root)
    precondition = {
        "checked_utc": datetime.now(UTC).isoformat(),
        "root": str(root),
        "root_absent_before_creation": absent,
        "inherited_pytest_debug_temproot": inherited,
        "strategy": "Unique process-local PYTEST_DEBUG_TEMPROOT; no explicit basetemp",
    }
    evidence = Path(evidence)
    public_record(precondition, evidence.with_suffix(".precondition.json"))
    if not absent:
        raise FileExistsError("refusing to reuse a temporary root")
    root.mkdir(mode=0o700)
    probe = root / "synthetic-access-probe.txt"
    with probe.open("xb") as stream:
        stream.write(b"synthetic-pytest-temporary-root-probe")
    readable = probe.read_bytes() == b"synthetic-pytest-temporary-root-probe"
    with os.scandir(root) as entries:
        enumerable = any(entry.name == probe.name for entry in entries)
    if not readable or not enumerable:
        raise OSError("temporary root access probe failed")
    environment = os.environ.copy()
    environment["PYTEST_DEBUG_TEMPROOT"] = str(root)
    public_record(
        {
            **precondition,
            "verified_utc": datetime.now(UTC).isoformat(),
            "exclusive_creation": True,
            "synthetic_write_read_enumeration": True,
            "child_environment_override": {"PYTEST_DEBUG_TEMPROOT": str(root)},
            "parent_environment_unchanged": os.environ.get("PYTEST_DEBUG_TEMPROOT") == inherited,
            "existing_user_directories_changed": False,
            "original_default_root_repaired": False,
            "retention": "New root retained; existing user caches/temp directories untouched",
            "exit_code": 0,
        },
        evidence,
    )
    return environment
