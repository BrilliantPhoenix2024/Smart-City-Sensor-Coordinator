"""DEC-12 evaluator controls, independent oracles and projection sensitivity."""

import asyncio
import copy
import csv
import hashlib
import json
from collections import Counter

import pytest

from .test_experiments import load

evaluation = load("evaluate_determinism")


def case(profile="normal", order="TAN", layer="core"):
    return dict(
        run_id="verification-fixture", profile=profile, order=order, seed=10400, layer=layer
    )


def test_frozen_roster_has_no_duplicates_and_bounded_live_attempts():
    runs, pairs = evaluation.roster()
    assert len({r["run_id"] for r in runs}) == len(runs) == 179
    assert len(pairs) == 108
    assert sum(r["layer"] == "live" for r in runs) == 4
    assert sum(p["expected"] == "CHANGED_INPUT" for p in pairs) == 7


@pytest.mark.parametrize("profile", list(evaluation.load_plan()["profiles"]))
def test_independent_history_oracle_and_order_equivalence(profile):
    left = evaluation.core_trace(case(profile))
    right = evaluation.core_trace(case(profile, "NAT"))
    assert left["conformance"]["errors"] == []
    assert right["conformance"]["errors"] == []
    assert evaluation.compare(left, right, "MATCH")["check_pass"]


def test_all_six_orders_and_identical_script_replay():
    reference = evaluation.core_trace(case())
    for order in evaluation.ORDERS:
        other = evaluation.core_trace(case(order=order))
        assert evaluation.compare(reference, other, "MATCH")["check_pass"]


@pytest.mark.parametrize(
    "profiles",
    [
        ("threshold_low", "threshold_high"),
        ("within_low", "within_high"),
        ("cutoff_before", "cutoff_exact"),
        ("cancel_before", "cancel_after"),
    ],
)
def test_changed_input_negative_controls(profiles):
    left, right = (evaluation.core_trace(case(p)) for p in profiles)
    result = evaluation.compare(left, right, "CHANGED_INPUT")
    assert result["check_pass"]


@pytest.mark.parametrize("mode", evaluation.load_plan()["actor_modes"])
def test_actor_priority_health_provenance_and_lease(mode):
    async def verify():
        left = await evaluation.actor_trace(case(mode, layer="actor"))
        right = await evaluation.actor_trace(case(mode, "NAT", "actor"))
        assert left["conformance"]["errors"] == []
        assert right["conformance"]["errors"] == []
        assert evaluation.compare(left, right, "MATCH")["check_pass"]

    asyncio.run(verify())


def test_wrong_equal_runs_and_unknown_never_mask_single_run_failure():
    left = evaluation.core_trace(case())
    wrong = copy.deepcopy(left)
    wrong["conformance"] = dict(status="FAIL", errors=["Injected oracle discrepancy"])
    result = evaluation.compare(wrong, wrong, "MATCH")
    assert result["classification"] == "MATCH" and not result["check_pass"]
    wrong["input_signature"] = None
    assert not evaluation.compare(wrong, wrong, "UNKNOWN")["check_pass"]


def test_projection_controls_retain_material_data_and_control_order():
    left = evaluation.core_trace(case())
    for mutation in ("miss", "commit", "readiness"):
        changed = copy.deepcopy(left)
        transitions = changed["projection"]["transitions"]
        if mutation == "miss":
            transitions[0]["misses"][0] += 1
        elif mutation == "commit":
            del transitions[
                next(i for i, t in enumerate(transitions) if t["transition"]["id"] == "T15")
            ]
        else:
            transitions[0]["ready"] = not transitions[0]["ready"]
        assert evaluation.compare(left, changed, "MATCH")["classification"] == "COUNTEREXAMPLE"
        assert evaluation.first_difference(left["projection"], changed["projection"])


def test_uuid_entropy_removed_but_correlation_roles_retained():
    item = {"epoch": "a" * 32, "operation": {"epoch": "0" * 32, "slot": 2}, "revision": 9}
    assert evaluation.normalize(item, "a" * 32) == {
        "epoch": "CURRENT",
        "operation": {"epoch": "OLD", "slot": 2},
    }
    signature = evaluation.signature(case())
    assert "candidate" not in str(signature) and "admitted" not in str(signature)


def test_lightweight_publication_preserves_provenance_without_raw_dataset_dependency():
    """Runs in hosted clean checkout; raw archive absence never skips validation."""
    root = evaluation.ROOT / "experiments/results/phase10_publication"
    distribution = json.loads((root / "distribution.json").read_text(encoding="utf-8"))
    inventory = {row["path"]: row for row in distribution["files"]}
    assert len(inventory) == len(distribution["files"]) == distribution["original_files"] == 183
    assert sum(row["bytes"] for row in inventory.values()) == 278651908
    assert distribution["original_bytes"] == 278651908
    assert all(
        "/" not in name and "\\" not in name and name not in {".", ".."} for name in inventory
    )
    assert len(distribution["archive_sha256"]) == 64
    assert all(value == "PASS" for value in distribution["checks"].values())
    for name in ("ledger.json", "summary.json", "comparisons.csv"):
        data = (root / name).read_bytes()
        assert len(data) == inventory[name]["bytes"]
        assert hashlib.sha256(data).hexdigest() == inventory[name]["sha256"]
    ledger = json.loads((root / "ledger.json").read_text(encoding="utf-8"))
    # Historical provenance is a frozen revision, not a forever-current source manifest.
    assert (
        distribution["source_identity"]
        == ledger["source_identity"]
        == ("7b8dd1b866823a29d137eb30a206c6434cea8903c18d3e2bcd59647048a44143")
    )
    assert len(ledger["runs"]) == 179 and all(r["status"] == "COMPLETE" for r in ledger["runs"])
    summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
    with (root / "comparisons.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == summary["comparisons"] == 108
    assert dict(Counter(r["classification"] for r in rows)) == summary["classifications"]
    assert all(r["check_pass"] == "True" for r in rows)
    assert summary["classifications"] == {"MATCH": 99, "CHANGED_INPUT": 7, "UNKNOWN": 2}
    controls = json.loads((root / "synthetic_controls_summary.json").read_text(encoding="utf-8"))
    assert controls["original_sha256"] == inventory["synthetic_controls.json"]["sha256"]
    assert len(controls["controls"]) == summary["synthetic_controls_detected"] == 2
    assert all(c["synthetic"] and c["detected"] for c in controls["controls"])
