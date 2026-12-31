"""Opt-in measurement safety, exact schedule and NA/clustered estimation tests."""

import asyncio
import importlib.util
import json
from pathlib import Path

import pytest

from smart_city.coordinator.core import CoordinatorCore
from smart_city.coordinator.messages import CanonicalReading, Event, Kind, OperationKey
from smart_city.coordinator.policy import SENSORS, demo_policy
from smart_city.experiments.capture import Capture
from smart_city.experiments.records import derive
from smart_city.sensors.protocol import UNITS, Reading

ROOT = Path(__file__).resolve().parents[2]
EPOCH = "0123456789abcdef0123456789abcdef"


def load(name):
    spec = importlib.util.spec_from_file_location(
        name, ROOT / "experiments/scripts" / (name + ".py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def trace(capture=None):
    time, calls = [-1.0], []

    def clock():
        calls.append(time[0])
        return time[0]

    core = CoordinatorCore(clock=clock, delta=1, window=0.8, epoch=EPOCH, capture=capture)
    core.consider(Event(Kind.INIT_OK, attempt=0))
    for slot in range(4):
        time[0] = slot
        core.advance()
        for sensor, value in zip(SENSORS, (12, 12, 60), strict=True):
            core.consider(Reading(EPOCH, slot, sensor, slot, value, UNITS[sensor]))
        time[0] = slot + 0.8
        core.advance()
        state = core.inspect()
        core.consider(
            Event(
                Kind.EVAL_OK,
                EPOCH,
                slot,
                state.evaluation,
                value=demo_policy(tuple(x.value for x in state.frozen)),
                source="evaluation",
            )
        )
        core.consider(Event(Kind.PUB_OK, EPOCH, slot, core.inspect().publication))
    return core.inspect(), calls


def test_capture_preserves_core_and_clock_calls():
    capture = Capture()
    plain, plain_calls = trace()
    measured, measured_calls = trace(capture)
    assert measured == plain
    assert measured_calls == plain_calls
    events = json.loads(json.dumps(capture.serialize(), allow_nan=False))
    commits = [e for e in events if e["kind"] == "transition" and e["transition"]["id"] == "T15"]
    assert [e["snapshot"]["slot"] for e in commits] == [0, 1, 2, 3]
    assert commits[0]["snapshot"]["committed_at"] == 0.8
    assert commits[-1]["owner_revision"] > commits[0]["owner_revision"]


def test_capture_bounds_and_no_delegation():
    c = Capture(1, 1)
    c.event("unused", None)
    c.event("unused", None)
    c.response({"status": 503})
    c.response({"status": 200})
    assert len(c.events) == len(c.http) == 1
    assert c.lost == 2
    with pytest.raises(ValueError):
        Capture(0)
    with pytest.raises(TypeError):
        CoordinatorCore(capture=object())


def test_matching_http_and_metric_origins():
    c = Capture()
    trace(c)
    slots, sensors, summary = derive(
        c.serialize(),
        [
            {"status": 200, "epoch": "different", "snapshot_slot": 3, "end": 3.81},
            {"status": 200, "epoch": EPOCH, "snapshot_slot": 3, "end": 3.83},
        ],
        "N",
        "COMPLETE",
        4,
        0,
    )
    s = slots[3]
    assert s["round_ms"] == pytest.approx(800)
    assert s["rest_ms"] == pytest.approx(830)
    assert s["exposure_ms"] == pytest.approx(30)
    assert s["compute_ms"] is None
    assert slots[4]["round_ms"] is None and slots[4]["round_na"] == "NOT_OPENED"
    assert len(sensors) == 12
    assert summary["publication_ratio"] == 1 / 30


@pytest.mark.parametrize(
    "status,lost,expected",
    [
        ("COMPLETE", 0, "RIGHT_CENSORED"),
        ("FAILURE", 0, "FAILURE"),
        ("COMPLETE", 1, "UNKNOWN"),
    ],
)
def test_nonoccurrence_censoring_is_not_failure(status, lost, expected):
    c = Capture()
    trace(c)
    _, _, result = derive(c.serialize(), [], "F", status, 34, lost)
    assert result["degradation_status"] == expected
    assert result["degradation_s"] is None
    if lost:
        assert result["publication_ratio"] is None
        assert result["degradation_followup_s"] == 0


def test_no_session_no_synthetic_latencies():
    slots, sensors, summary = derive([], [], "L", "FAILURE", 12, 0)
    assert all(r["S"] is None and r["round_ms"] is None for r in slots)
    assert sensors == []
    assert summary["publication_ratio"] == 0
    assert summary["recovery_status"] == "FAILURE"


def test_schedule_exact_repetitions_seeds_and_pilot_exclusion():
    runner = load("run_experiments")
    runs = runner.schedule()
    assert len(runs) == len({r["run_id"] for r in runs}) == 98
    assert [r["seed"] for r in runs[:2]] == [4199, 4199]
    for block in range(12):
        selected = [r for r in runs if r["block"] == block]
        assert len(selected) == 8
        assert {r["scenario"] for r in selected} == set(runner.IDS)
        assert {r["seed"] for r in selected} == {4200 + 100 * block}
    assert runner.schedule() == runs


def test_fault_schedules_preserve_slot_keys():
    runner = load("run_experiments")
    assert runner.scenario_config("F").silent == frozenset({("air_quality", 8)})
    assert len(runner.scenario_config("M").silent) == 10
    assert runner.scenario_config("B").delay("air_quality", 9) == 0.6
    assert runner.scenario_config("A").delay("traffic", 32) == 0.04
    assert ("noise", 11) in runner.scenario_config("R").silent


@pytest.mark.parametrize("status", ["COMPLETE", "FAILURE", "UNKNOWN"])
def test_final_measurement_status_cannot_be_overwritten_by_running_ledger(status):
    runner = load("run_experiments")
    spec = {"run_id": "P-N", "status": "RUNNING", "seed": 4199}
    result = runner.completed_record(spec, {"status": status, "commits": 30}, reason=None)
    assert result["status"] == status and result["run_id"] == "P-N"
    assert spec["status"] == "RUNNING"


def test_primary_estimand_uses_runs_and_bootstrap_blocks():
    analysis = load("analyze_experiments")
    # Unequal valid slot counts must not change equal run weighting.
    means = [analysis.describe([1] * 30)["mean"], analysis.describe([9])["mean"]]
    assert analysis.describe(means)["mean"] == 5
    assert analysis.interval(means + [None] * 10) == (None, None)
    assert analysis.interval([2] * 6 + [None] * 6) == (2, 2)
    assert analysis.interval(list(range(12))) == analysis.interval(list(range(12)))
    assert analysis.describe([])["mean"] is None
    assert analysis.describe([0])["p95"] == 0


@pytest.mark.parametrize("fail", [False, True])
def test_policy_capture_is_single_execution_and_failure_is_separate(monkeypatch, fail):
    from smart_city.actors.lifecycle import IngressPorts
    from smart_city.coordinator import actor as module

    calls = []

    def policy(readings):
        calls.append(readings)
        if fail:
            raise ValueError("controlled policy exception")
        return demo_policy(readings)

    async def check():
        capture = Capture()
        ticks = iter([1.0, 1.002])
        actor = module.Coordinator(IngressPorts(), capture=capture, clock=lambda: next(ticks))
        readings = tuple(CanonicalReading(s, 12, UNITS[s]) for s in SENSORS)
        key = OperationKey(EPOCH, 0, "EVALUATION")
        await actor._evaluate(key, readings)
        _, _, request = actor._controls.get_nowait()
        assert request.value.kind == (Kind.EVAL_FAIL if fail else Kind.EVAL_OK)
        events = capture.serialize()
        assert [e["kind"] for e in events] == ["F_START", "F_ERROR" if fail else "F_END"]
        assert events[1]["time"] - events[0]["time"] == pytest.approx(0.002)

    monkeypatch.setattr(module, "demo_policy", policy)
    asyncio.run(check())
    assert len(calls) == 1
