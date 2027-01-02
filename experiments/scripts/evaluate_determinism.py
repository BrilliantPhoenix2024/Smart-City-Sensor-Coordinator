"""Bounded DEC-12 evaluation; retain every attempt, no Phase 09 campaign invocation."""

import argparse
import asyncio
import copy
import csv
import hashlib
import json
import os
import platform
import socket
import subprocess
import sys
import threading
from collections import Counter
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import uvicorn

from smart_city.actors.lifecycle import IngressPorts, supervise
from smart_city.actors.messages import (
    ComponentHealth,
    HealthObservation,
    HealthProbe,
    ValidatedReading,
)
from smart_city.api.app import create_app
from smart_city.api.runtime import Config
from smart_city.coordinator.actor import Coordinator, _Request
from smart_city.coordinator.core import CoordinatorCore
from smart_city.coordinator.messages import Event, Kind
from smart_city.coordinator.policy import SENSORS, demo_policy
from smart_city.experiments.capture import Capture
from smart_city.sensors.protocol import UNITS, Reading
from smart_city.sensors.simulation import GENERATORS, Scenario

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "experiments/scenarios/phase10_cases.json"
SPEC = ROOT / "docs/formal/observational_determinism_proposal.md"
BASELINE = "9a82d11c55081ab98aae6acdcf7de6c76fc4ff01"
ORDERS = ("TAN", "TNA", "ATN", "ANT", "NTA", "NAT")
NAMES = dict(zip("TAN", SENSORS, strict=True))
IGNORED = {
    "observed_at",
    "scheduled_at",
    "committed_at",
    "cutoff",
    "origin",
    "elapsed_at_cutoff",
    "snapshot_age_seconds",
    "owner_revision",
    "revision",
    "uptime_seconds",
    "last_round_latency_ms",
    "transitions",
}


class Clock:
    value = -1.0

    def __call__(self):
        return self.value


def load_plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def source_identity():
    digest = hashlib.sha256()
    for path in [Path(__file__), PLAN, *sorted((ROOT / "src/smart_city").rglob("*.py"))]:
        digest.update(
            path.relative_to(ROOT).as_posix().encode() + b"\0" + path.read_bytes() + b"\0"
        )
    return digest.hexdigest()


def normalize(value, epoch):
    if isinstance(value, dict):
        return {
            key: ("CURRENT" if item == epoch else "OLD" if item == "0" * 32 else item)
            if key == "epoch"
            else normalize(item, epoch)
            for key, item in value.items()
            if key not in IGNORED
        }
    if isinstance(value, (tuple, list)):
        return [normalize(item, epoch) for item in value]
    return value


def values_for(seed, profile):
    generators = [GENERATORS[s](seed + i) for i, s in enumerate(SENSORS)]
    values = []
    for _ in range(8):
        t, a, n = (next(g) for g in generators)
        row = {"traffic": min(19, t), "air_quality": min(34.0, a), "noise": min(69.0, n)}
        if profile == "alert":
            row["traffic"] = 20
        values.append(row)
    overrides = {"threshold_low": 19, "threshold_high": 20, "within_low": 12, "within_high": 13}
    if profile in overrides:
        values[2]["traffic"] = overrides[profile]
    return values


def profile_config(profile):
    return load_plan()["profiles"].get(profile, {})


def messages_for(profile, seed, order, slot, epoch):
    config = profile_config(profile)
    values = values_for(seed, profile)[slot]
    messages = []
    for letter in order:
        sensor = NAMES[letter]
        if slot in config.get("silence", {}).get(sensor, []):
            continue
        vals = [values[sensor]]
        if slot in config.get("duplicate_slots", []) and sensor == "traffic":
            vals *= 2
        if slot in config.get("conflict_slots", []) and sensor == "air_quality":
            vals = [values[sensor], values[sensor] + 1, values[sensor] + 1]
            if order == "NAT":
                vals.reverse()
        for value in vals:
            messages.append(Reading(epoch, slot, sensor, slot, value, UNITS[sensor]))
    result = []
    for i, message in enumerate(messages):
        offset = 0.15 + i * 0.30 / max(1, len(messages) - 1)
        if "boundary_air" in config and slot == 2 and message.sensor_id == "air_quality":
            offset = 0.8 + config["boundary_air"]
        result.append((slot + offset, message, True))
    if config.get("invalid_slot") == slot:
        base = Reading(epoch, slot, "traffic", slot, values["traffic"], UNITS["traffic"])
        extras = [
            replace(base, unit="wrong"),
            replace(base, value=True),
            replace(base, sensor_id="absent"),
        ]
        result += [(slot + 0.55 + i * 0.01, m, False) for i, m in enumerate(extras)]
        result += [
            (slot + 0.59, replace(base, epoch="0" * 32), True),
            (slot + 0.60, replace(base, slot_id=slot + 1), True),
        ]
    return sorted(result, key=lambda x: x[0])


def timing_class(time, slot):
    if time < slot:
        return "BEFORE_OPEN"
    if time < slot + 0.8:
        return "INSIDE"
    if time == slot + 0.8:
        return "AT_C"
    return "AFTER_C"


def signature(case):
    config = profile_config(case["profile"])
    blocks = []
    for k in range(8):
        inputs = []
        for time, reading, valid in messages_for(
            case["profile"], case["seed"], case["order"], k, "f" * 32
        ):
            value = asdict(reading)
            value["epoch"] = "CURRENT" if reading.epoch == "f" * 32 else "OLD"
            inputs.append({"message": value, "valid": valid, "clock_class": timing_class(time, k)})
        blocks.append(sorted(inputs, key=lambda x: json.dumps(x, sort_keys=True)))
    controls = {
        key: config[key]
        for key in (
            "unready",
            "restore",
            "eval_failure",
            "eval_expiry",
            "publication_failure",
            "publication_expiry",
            "cancel_before",
            "cancel_after",
            "stale_operations",
        )
        if key in config
    }
    return {
        "version": "DEC12-I-v1",
        "layer": "core",
        "seed": case["seed"],
        "initial": "fresh/INIT pending/three fixed sensors",
        "delta": 1,
        "window": 0.8,
        "horizon": "through E7 including next OPEN",
        "blocks": blocks,
        "controls": controls,
    }


def roster():
    plan = load_plan()
    runs, pairs = [], []
    for profile in plan["profiles"]:
        for seed in plan["seeds"]:
            orders = ORDERS if profile in ("normal", "alert") else ("TAN", "NAT")
            ids = []
            for order in orders:
                name = f"core-{profile}-{seed}-{order}"
                runs.append(
                    dict(run_id=name, layer="core", profile=profile, seed=seed, order=order)
                )
                ids.append(name)
            pairs += [
                dict(pair_id=f"positive-{name}", left=ids[0], right=name, expected="MATCH")
                for name in ids[1:]
            ]
    for seed in plan["seeds"]:
        name = f"core-repeat-{seed}"
        runs.append(dict(run_id=name, layer="core", profile="normal", seed=seed, order="TAN"))
        pairs.append(
            dict(
                pair_id=f"repeat-{seed}",
                left=f"core-normal-{seed}-TAN",
                right=name,
                expected="MATCH",
            )
        )
    for profile in ("threshold_low", "threshold_high", "within_low", "within_high"):
        runs.append(
            dict(
                run_id=f"core-{profile}-10400-TAN",
                layer="core",
                profile=profile,
                seed=10400,
                order="TAN",
            )
        )
    negatives = [
        ("threshold_low", "threshold_high"),
        ("within_low", "within_high"),
        ("normal", "first_miss"),
        ("cutoff_before", "cutoff_exact"),
        ("normal", "readiness"),
        ("normal", "pub_fail"),
        ("cancel_before", "cancel_after"),
    ]
    pairs += [
        dict(
            pair_id=f"negative-{i}",
            left=f"core-{a}-10400-TAN",
            right=f"core-{b}-10400-TAN",
            expected="CHANGED_INPUT",
        )
        for i, (a, b) in enumerate(negatives)
    ]
    for mode in plan["actor_modes"]:
        for seed in plan["seeds"]:
            ids = []
            for order in ("TAN", "NAT"):
                name = f"actor-{mode}-{seed}-{order}"
                runs.append(dict(run_id=name, layer="actor", profile=mode, seed=seed, order=order))
                ids.append(name)
            pairs.append(
                dict(pair_id=f"actor-{mode}-{seed}", left=ids[0], right=ids[1], expected="MATCH")
            )
    for profile in plan["live"]["pairs"]:
        ids = []
        for order in ("TAN", "NAT"):
            name = f"live-{profile}-{order}"
            runs.append(dict(run_id=name, layer="live", profile=profile, seed=10400, order=order))
            ids.append(name)
        pairs.append(dict(pair_id=f"live-{profile}", left=ids[0], right=ids[1], expected="UNKNOWN"))
    return runs, pairs


def project(events, observations, diagnostics, epoch):
    transitions = []
    for e in events:
        if e["kind"] == "transition" and e["transition"]["id"] not in ("T05", "T90"):
            transitions.append(normalize(e, epoch))
    return {
        "version": "DEC12-P-v1",
        "transitions": transitions,
        "observations": normalize(observations, epoch),
        "diagnostics": sorted([[*key, count] for key, count in diagnostics.items()], key=str),
    }


def inspect_record(core):
    result = asdict(core.inspect())
    result.pop("transitions")
    return result


def expected_slots(case):
    """Independent fixture oracle: not based on admissions, actual F or receipts."""
    config = profile_config(case["profile"])
    ready, degraded, recovery = True, False, False
    misses, last, expected = dict.fromkeys(SENSORS, 0), {}, []
    for k in range(8):
        if config.get("unready") == k:
            ready = False
        if config.get("restore") == k:
            ready = True
        sets = {s: set() for s in SENSORS}
        for time, reading, valid in messages_for(case["profile"], case["seed"], "TAN", k, "f" * 32):
            if valid and reading.epoch == "f" * 32 and reading.slot_id == k and k <= time < k + 0.8:
                sets[reading.sensor_id].add(reading.value)
        fresh = {
            s: "FRESH" if len(v) == 1 else "CONFLICT" if v else "MISSING" for s, v in sets.items()
        }
        for s in SENSORS:
            misses[s] = 0 if fresh[s] == "FRESH" else misses[s] + 1
            if fresh[s] == "FRESH":
                last[s] = k, next(iter(sets[s]))
        complete = all(v == "FRESH" for v in fresh.values())
        outcome, evaluation, eligible, candidate = "SUPPRESSED", "NOT_RUN", False, None
        if not complete:
            if degraded or max(misses.values()) >= 2:
                degraded, recovery = True, True
        elif not ready:
            degraded, recovery, ready = True, True, False
        elif config.get("eval_failure") == k or config.get("eval_expiry") == k:
            evaluation = "ERROR"
            degraded, recovery, ready = True, True, False
        else:
            evaluation, eligible = "READY", True
            vals = [next(iter(sets[s])) for s in SENSORS]
            candidate = {
                "city_condition": "ALERT"
                if vals[0] >= 20 or vals[1] >= 35 or vals[2] >= 70
                else "NORMAL",
                "readings": [
                    dict(sensor_id=s, value=v, unit=UNITS[s])
                    for s, v in zip(SENSORS, vals, strict=True)
                ],
                "policy_id": "demo-threshold-v1",
            }
            if config.get("publication_failure") == k or config.get("cancel_before") == k:
                outcome = "FAILED"
                degraded, recovery, ready = True, True, False
            elif config.get("publication_expiry") == k:
                outcome = "UNCONFIRMED"
                degraded, recovery, ready = True, True, False
            else:
                outcome = "SUCCEEDED"
                degraded, recovery, ready = False, False, True
        expected.append(
            dict(
                slot=k,
                freshness=fresh,
                misses=list(misses.values()),
                source_slots={s: last[s][0] if s in last else None for s in SENSORS},
                last_values={s: last[s][1] if s in last else None for s in SENSORS},
                complete=complete,
                outcome=outcome,
                evaluation=evaluation,
                eligible=eligible,
                candidate=candidate,
                ready=ready,
                recovery_pending=recovery,
                degraded=degraded,
            )
        )
    return expected


def core_trace(case):
    clock, capture, epoch = Clock(), Capture(), uuid4().hex
    core = CoordinatorCore(clock=clock, delta=1, window=0.8, epoch=epoch, capture=capture)
    config = profile_config(case["profile"])
    raw, observations, diagnostics = [], [], Counter()

    def fire(time, message=None, *, label=None):
        clock.value = time
        transition = core.consider(message) if message is not None else None
        if message is None:
            core.advance()
        raw.append(
            {
                "time": time,
                "input": asdict(message) if message is not None else "advance",
                "label": label,
                "returned": asdict(transition) if transition else None,
            }
        )
        if transition and transition.id in ("T05", "T90"):
            sensor = message.sensor_id if isinstance(message, Reading) else str(message.kind)
            key_slot = message.slot_id if isinstance(message, Reading) else message.slot
            diagnostics[
                (
                    int(time) if time >= 0 else -1,
                    sensor,
                    key_slot,
                    transition.slot,
                    transition.id,
                    transition.reason,
                )
            ] += 1
        if label:
            observations.append({"barrier": label, "inspection": inspect_record(core)})
        return transition

    fire(-1, Event(Kind.INIT_OK, attempt=0), label="startup")
    for k in range(8):
        fire(k, label=f"open-{k}")
        if config.get("unready") == k or config.get("restore") == k:
            fire(
                k + 0.1,
                Event(Kind.READINESS, epoch, value=config.get("restore") == k),
                label=f"readiness-{k}",
            )
        for time, message, _valid in messages_for(
            case["profile"], case["seed"], case["order"], k, epoch
        ):
            fire(time, message)
        fire(k + 0.81, label=f"cutoff-{k}")
        request = core.evaluation_request()
        if request:
            key, readings = request
            if config.get("eval_expiry") == k:
                fire(
                    k + 1,
                    Event(
                        Kind.EVAL_OK,
                        epoch,
                        k,
                        key,
                        value=demo_policy(readings),
                        source="evaluation",
                    ),
                    label=f"late-eval-{k}",
                )
                continue
            fire(
                k + 0.85,
                Event(
                    Kind.EVAL_FAIL if config.get("eval_failure") == k else Kind.EVAL_OK,
                    epoch,
                    k,
                    key,
                    value=None if config.get("eval_failure") == k else demo_policy(readings),
                    source="evaluation",
                ),
                label=f"evaluation-{k}",
            )
        offer = core.publication_offer()
        if offer:
            event = Event(Kind.PUB_OK, epoch, k, offer.operation)
            if config.get("publication_expiry") == k:
                fire(k + 1, event, label=f"late-publication-{k}")
                continue
            if config.get("cancel_before") == k:
                fire(k + 0.87, replace(event, kind=Kind.CANCEL), label=f"cancel-before-{k}")
            fire(
                k + 0.90,
                replace(event, kind=Kind.PUB_FAIL)
                if config.get("publication_failure") == k
                else event,
                label=f"publication-{k}",
            )
            if config.get("cancel_after") == k:
                fire(k + 0.92, replace(event, kind=Kind.CANCEL), label=f"cancel-after-{k}")
            if k in config.get("stale_operations", []):
                fire(k + 0.93, event, label=f"stale-publication-{k}")
        fire(k + 0.95, label=f"settled-{k}")
    fire(8, label="horizon")
    state = inspect_record(core)
    errors = []
    expected = expected_slots(case)
    results = {r["slot"]: r for r in state["results"]}
    receipts = {r["slot"]: r for r in state["receipts"]}
    if set(results) != set(range(8)) or set(receipts) != set(range(8)):
        errors.append("Not exactly eight resolved results/receipts")
    for exp in expected:
        k = exp["slot"]
        result, receipt = results.get(k), receipts.get(k)
        if not result or not receipt:
            continue
        actual = {
            "freshness": {r["sensor_id"]: r["freshness"] for r in result["inputs"]},
            "misses": list(result["misses"]),
            "source_slots": {r["sensor_id"]: r["source_slot"] for r in result["diagnostics"]},
            "last_values": {
                r["sensor_id"]: r["last_value"]["value"] if r["last_value"] else None
                for r in result["diagnostics"]
            },
            "complete": result["data_quality"] == "COMPLETE",
            "outcome": receipt["outcome"],
            "evaluation": result["evaluation"],
            "eligible": result["eligible"],
            "candidate": normalize(result["candidate"], epoch),
        }
        for key, value in actual.items():
            if value != exp[key]:
                errors.append(f"slot {k}: {key} mismatch")
        barrier = next(
            (
                o
                for o in observations
                if o["barrier"] in (f"settled-{k}", f"late-eval-{k}", f"late-publication-{k}")
            ),
            None,
        )
        if barrier:
            view = barrier["inspection"]["observation"]
            for name in ("ready", "recovery_pending"):
                if view[name] != exp[name]:
                    errors.append(f"slot {k}: independent {name} mismatch")
            if (view["state"] == "DEGRADED") != exp["degraded"]:
                errors.append(f"slot {k}: independent control state mismatch")
    expected_rejections = Counter()
    for k in range(8):
        for time, reading, valid in messages_for(
            case["profile"], case["seed"], case["order"], k, epoch
        ):
            if not valid:
                expected_rejections["MALFORMED_READING"] += 1
            elif reading.epoch != epoch or reading.slot_id != k or not k <= time < k + 0.8:
                expected_rejections["READING_WINDOW_OR_CONTEXT"] += 1
    actual_reading_rejections = Counter()
    for key, count in diagnostics.items():
        if key[4] == "T90" and key[1] in (*SENSORS, "absent"):
            actual_reading_rejections[key[5]] += count
    if actual_reading_rejections != expected_rejections:
        errors.append("Independent reading rejection reasons/counts mismatch")
    events = capture.serialize()
    commits = [e for e in events if e["kind"] == "transition" and e["transition"]["id"] == "T15"]
    if len({e["transition"]["slot"] for e in commits}) != len(commits):
        errors.append("Duplicate normal commit")
    for e in commits:
        if not e["result"]["eligible"] or not all(
            i["freshness"] == "FRESH" for i in e["result"]["inputs"]
        ):
            errors.append("Nonfresh/ineligible normal commit")
        if e["snapshot"]["committed_at"] >= e["session"]["origin"] + e["snapshot"]["slot"] + 1:
            errors.append("Expired commit")
    versions = {}
    for e in events:
        if e["kind"] == "transition" and e["result"]:
            k = e["result"]["slot"]
            if k in versions and versions[k] != e["result"]:
                errors.append(f"Mutable SlotResult {k}")
            versions[k] = e["result"]
    if capture.lost:
        errors.append("Capture overflow")
    return {
        "run_id": case["run_id"],
        "case": case,
        "epoch": epoch,
        "complete": True,
        "input_signature": signature(case),
        "projection": project(events, observations, diagnostics, epoch),
        "conformance": {"status": "FAIL" if errors else "PASS", "errors": errors},
        "expected": expected,
        "raw_inputs": raw,
        "events": events,
        "raw_observations": observations,
        "diagnostic_counts": [[*key, count] for key, count in diagnostics.items()],
    }


def compare(left, right, expected):
    conform = [left["conformance"]["status"], right["conformance"]["status"]]
    if not left.get("complete") or not right.get("complete"):
        status, different = "UNKNOWN", None
    elif left.get("input_signature") is None or right.get("input_signature") is None:
        status, different = "UNKNOWN", left.get("projection") != right.get("projection")
    else:
        different = left["projection"] != right["projection"]
        same_input = left["input_signature"] == right["input_signature"]
        status = ("COUNTEREXAMPLE" if different else "MATCH") if same_input else "CHANGED_INPUT"
    accepted = status == expected and (different if expected == "CHANGED_INPUT" else True)
    if expected != "UNKNOWN":
        accepted = accepted and conform == ["PASS", "PASS"]
    accepted = accepted and "FAIL" not in conform
    if expected == "MATCH" and status == "CHANGED_INPUT":
        status, accepted = (
            "FAILED",
            False,
        )  # Controlled fixture/signature defect, not external premise.
    return {
        "classification": status,
        "projected_difference": different,
        "left_conformance": conform[0],
        "right_conformance": conform[1],
        "expected": expected,
        "check_pass": bool(accepted),
    }


def first_difference(left, right, path="P"):
    if type(left) is not type(right):
        return path
    if isinstance(left, dict):
        for key in sorted(left.keys() | right.keys()):
            if key not in left or key not in right:
                return path + "." + key
            found = first_difference(left[key], right[key], path + "." + key)
            if found:
                return found
        return None
    if isinstance(left, list):
        if len(left) != len(right):
            return path + ".length"
        for i, (a, b) in enumerate(zip(left, right, strict=True)):
            found = first_difference(a, b, f"{path}[{i}]")
            if found:
                return found
        return None
    return path if left != right else None


async def actor_trace(case):
    """Reuse the approved blocked-health-reply priority fixture, with full inputs."""
    blocked = asyncio.Event()

    class HealthQueue(asyncio.Queue):
        async def put(self, value):
            if self.full():
                blocked.set()
            await super().put(value)

    clock, capture, epoch = Clock(), Capture(), uuid4().hex
    health = HealthQueue(maxsize=32)
    ports = IngressPorts(health=health)
    actor = Coordinator(ports, clock=clock, epoch=epoch, health_required=True, capture=capture)
    inputs, observations, diagnostics, errors = [], [], Counter(), []
    mode = case["profile"]

    def evidence(sequence, healthy, revision, time):
        return HealthObservation(
            sequence,
            time,
            tuple(
                ComponentHealth(s, 1, time, healthy)
                for s in (*SENSORS, "rest-publisher", "sr-coordinator")
            ),
            revision,
        )

    def record(event, time, role):
        inputs.append({"time": time, "role": role, "input": asdict(event)})

    async def send(event, role):
        record(event, clock(), role)
        return await actor.send(event)

    async def observe(label):
        inspection = asdict(await actor.inspect())
        inspection.pop("transitions")
        observations.append({"barrier": label, "inspection": inspection})
        return inspection

    async with asyncio.timeout(4), supervise([actor]):
        await actor.started.wait()
        await send(Event(Kind.INIT_OK, attempt=0), "startup")
        if mode == "lease":
            clock.value = -0.1
            view = await actor.view()
            await send(
                Event(Kind.READINESS, epoch, value=evidence(1, True, view.revision, clock())),
                "initial-health",
            )
        clock.value = 0
        await observe("open")
        if mode != "lease":
            clock.value = 0.05
            view = await actor.view()
            await send(
                Event(Kind.READINESS, epoch, value=evidence(1, True, view.revision, clock())),
                "initial-health",
            )
        for time, reading, _ in messages_for("normal", case["seed"], case["order"], 0, epoch):
            clock.value = time
            record(reading, time, "reading")
            await ports.readings.put(ValidatedReading(reading, 1))
            await ports.readings.join()
        clock.value = 0.8
        await actor.view()  # Wake the existing owner/calendar and private worker.
        offer = await asyncio.wait_for(actor.offers.get(), 1)
        actor.offers.task_done()
        inspection = await observe("publishing")
        revision = inspection["observation"]["revision"]
        clock.value = 0.9 if mode == "lease" else 0.85
        for _ in range(32):
            health.put_nowait(None)
        probe = HealthProbe(epoch, 10)
        record(probe, clock(), "block-heartbeat-reply")
        actor._controls.put_nowait((0, next(actor._serial), _Request(probe, None)))
        commit = Event(Kind.PUB_OK, epoch, 0, offer.operation)
        reply = asyncio.get_running_loop().create_future()
        record(commit, clock(), "commit-prefetched-behind-probe")
        actor._controls.put_nowait((10, next(actor._serial), _Request(commit, reply)))
        await asyncio.wait_for(blocked.wait(), 1)
        controls = []
        if mode == "cancel":
            controls.append(Event(Kind.CANCEL, epoch, 0, offer.operation))
        elif mode in ("not_ready", "fifo", "stale"):
            sequences = [(1, True)] if mode == "stale" else [(2, False)]
            if mode == "fifo":
                sequences.append((3, True))
            for sequence, healthy in sequences:
                controls.append(
                    Event(
                        Kind.READINESS, epoch, value=evidence(sequence, healthy, revision, clock())
                    )
                )
        replies = []
        for event in controls:
            future = asyncio.get_running_loop().create_future()
            record(event, clock(), "priority-control-while-probe-blocked")
            actor._controls.put_nowait((0, next(actor._serial), _Request(event, future)))
            replies.append(future)
        health.get_nowait()
        health.task_done()
        reactions = await asyncio.gather(*replies, reply)
        expected_reactions = {
            "not_ready": ["T18", "T90"],
            "cancel": ["T16", "T90"],
            "fifo": ["T18", "T18", "T15"],
            "stale": ["T90", "T15"],
            "lease": ["T90"],
        }[mode]
        if [r.id for r in reactions] != expected_reactions:
            errors.append("Control priority/FIFO/rejection mismatch")
        while not health.empty():
            health.get_nowait()
            health.task_done()
        await observe("after-controls")
        clock.value = 1
        final = await observe("expiry-and-next-open")
        receipt = next((r for r in final["receipts"] if r["slot"] == 0), None)
        expected = (
            "SUCCEEDED"
            if mode in ("fifo", "stale")
            else ("FAILED" if mode == "cancel" else "UNCONFIRMED")
        )
        if not receipt or receipt["outcome"] != expected:
            errors.append("Independent receipt outcome mismatch")
        if bool(final["observation"]["snapshot"]) != (expected == "SUCCEEDED"):
            errors.append("Unexpected/missing confirmed snapshot")
        result = next((r for r in final["results"] if r["slot"] == 0), None)
        if (
            not result
            or not result["eligible"]
            or normalize(result["candidate"], epoch)
            != expected_slots(dict(case, profile="normal"))[0]["candidate"]
        ):
            errors.append("Independent fresh result/policy mismatch")
    events = capture.serialize()
    for event in events:
        if event["kind"] == "transition" and event["transition"]["id"] in ("T05", "T90"):
            t = event["transition"]
            diagnostics[(t["slot"], t["id"], t["reason"])] += 1
    if capture.lost:
        errors.append("Capture overflow")
    return dict(
        run_id=case["run_id"],
        case=case,
        epoch=epoch,
        complete=True,
        input_signature={
            "version": "DEC12-I-v1",
            "layer": "actor",
            "mode": mode,
            "seed": case["seed"],
            "reading_multiset": signature(dict(case, profile="normal"))["blocks"][0],
            "control_script": load_plan()["actor_expected"][mode],
        },
        projection=project(events, observations, diagnostics, epoch),
        conformance={"status": "FAIL" if errors else "PASS", "errors": errors},
        raw_inputs=inputs,
        raw_observations=observations,
        events=events,
        diagnostic_counts=[[*key, count] for key, count in diagnostics.items()],
    )


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


async def live_trace(case, private):
    """Four maximum attempts; full operational readiness-input equivalence is UNKNOWN."""
    import http.client

    capture, errors, responses = Capture(), [], []
    broker = service = server = runtime = None
    broker_port, http_port = free_port(), free_port()
    binary = os.environ.get("MOSQUITTO_BIN", "mosquitto")
    config_path = private / (case["run_id"] + ".conf")
    config_path.write_text(
        f"listener {broker_port} 127.0.0.1\nallow_anonymous true\n"
        "persistence false\nmax_packet_size 2048\nlog_dest stderr\n",
        encoding="utf-8",
    )
    before_threads = {t.ident for t in threading.enumerate() if t.name.startswith("paho-")}
    inspection, info = None, None
    completed = False
    log = (private / (case["run_id"] + ".log")).open("x", encoding="utf-8")

    def query():
        client = http.client.HTTPConnection("127.0.0.1", http_port, timeout=0.25)
        try:
            client.request("GET", "/city/status")
            response = client.getresponse()
            return response.status, json.loads(response.read())
        finally:
            client.close()

    loop = asyncio.get_running_loop()
    try:
        async with asyncio.timeout(45):
            broker = subprocess.Popen(
                [binary, "-c", str(config_path)],
                stdout=log,
                stderr=log,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            async with asyncio.timeout(5):
                while True:
                    if broker.poll() is not None:
                        raise RuntimeError("Owned broker exited")
                    try:
                        _, writer = await asyncio.open_connection("127.0.0.1", broker_port)
                        writer.close()
                        await writer.wait_closed()
                        break
                    except OSError:
                        await asyncio.sleep(0.02)
            silence = (
                frozenset({("air_quality", 2), ("air_quality", 3)})
                if case["profile"] == "silence_recovery"
                else frozenset()
            )
            delays = tuple(
                (NAMES[letter], slot, rank * 0.02)
                for slot in range(8)
                for rank, letter in enumerate(case["order"])
            )
            app = create_app(
                Config(
                    broker_port=broker_port, slots=8, seed=10400, scenario=Scenario(silence, delays)
                ),
                capture=capture,
            )
            server = uvicorn.Server(
                uvicorn.Config(
                    app,
                    host="127.0.0.1",
                    port=http_port,
                    log_level="critical",
                    access_log=False,
                    loop="asyncio",
                    http="h11",
                    ws="none",
                    lifespan="on",
                    proxy_headers=False,
                    timeout_graceful_shutdown=2,
                )
            )
            service = asyncio.create_task(server.serve())
            async with asyncio.timeout(5):
                while not server.started:
                    if service.done():
                        await service
                        raise RuntimeError("HTTP startup failed")
                    await asyncio.sleep(0.01)
            runtime = app.state.runtime
            async with asyncio.timeout(5):
                info = await asyncio.shield(runtime.session)
            while loop.time() < info.origin + 8.5:
                start = loop.time()
                try:
                    status, body = await asyncio.to_thread(query)
                    responses.append(dict(start=start, end=loop.time(), status=status, body=body))
                except Exception as error:
                    responses.append(dict(start=start, end=loop.time(), error=type(error).__name__))
                await asyncio.sleep(max(0, start + 0.1 - loop.time()))
            inspection = asdict(await runtime.owner.inspect())
            completed = True
    except Exception as error:
        errors.append("Execution failure: " + type(error).__name__)
    finally:
        if service:
            server.should_exit = True
            try:
                async with asyncio.timeout(8):
                    await service
            except Exception as error:
                errors.append("HTTP cleanup: " + type(error).__name__)
                service.cancel()
                await asyncio.gather(service, return_exceptions=True)
        if broker:
            if broker.poll() is None:
                broker.terminate()
            try:
                await asyncio.to_thread(broker.wait, 3)
            except subprocess.TimeoutExpired:
                broker.kill()
                await asyncio.to_thread(broker.wait, 2)
                errors.append("Broker required forced cleanup")
        log.close()
    events = capture.serialize()
    epoch = info.epoch if info else "UNKNOWN"
    commits = [e for e in events if e["kind"] == "transition" and e["transition"]["id"] == "T15"]
    if len({e["transition"]["slot"] for e in commits}) != len(commits):
        errors.append("Duplicate normal commit")
    for event in commits:
        result = event["result"]
        if not result or not result["eligible"] or not event["ready"] or event["recovery_pending"]:
            errors.append("Commit violated freshness/readiness/recovery contract")
        if result and not all(r["freshness"] == "FRESH" for r in result["inputs"]):
            errors.append("Incomplete normal commit")
        if (
            info
            and event["snapshot"]["committed_at"] >= info.origin + event["snapshot"]["slot"] + 1
        ):
            errors.append("Expired normal commit")
    for response in responses:
        body = response.get("body", {})
        snapshot = body.get("snapshot")
        if response.get("status") == 200 and snapshot is None:
            errors.append("HTTP 200 without confirmed snapshot")
        if snapshot and not any(
            e["snapshot"]["slot"] == snapshot["slot"]
            and e["snapshot"]["committed_at"] <= response["end"]
            for e in commits
        ):
            errors.append("HTTP exposed unconfirmed candidate")
    if inspection and len([r for r in inspection["results"] if r["slot"] < 8]) != 8:
        errors.append("Eight completed slots not resolved")
    if capture.lost:
        errors.append("Capture overflow")
    threads = [
        t.name
        for t in threading.enumerate()
        if t.name.startswith("paho-") and t.ident not in before_threads
    ]
    if threads or (
        runtime
        and (
            not runtime.owner.stopped.is_set()
            or not runtime.publisher.stopped.is_set()
            or not all(s.stopped.is_set() for s in runtime.subscribers)
        )
    ):
        errors.append("Actor/network resources not cleaned up")
    return dict(
        run_id=case["run_id"],
        case=case,
        epoch=epoch,
        complete=completed,
        input_signature=None,
        declared_stimulus=dict(
            order=case["order"], seed=10400, silence=sorted(silence) if runtime else None
        ),
        equivalence_limitation=(
            "Full HealthObservation component provenance/owner references and "
            "owner-consideration classes not captured; cannot establish I equivalence "
            "from readiness outputs."
        ),
        projection=project(events, [], Counter(), epoch),
        conformance={
            "status": "FAIL" if errors else "UNKNOWN",
            "errors": errors,
            "observed_safety_checks": "FAIL" if errors else "PASS",
            "scope": (
                "Visible fresh/unique/unexpired commits, HTTP confirmation, eight results "
                "and cleanup; full health-input conformance not established."
            ),
        },
        events=events,
        http=responses,
        final_inspection=inspection,
        normal_commits=len(commits),
        capture_lost=capture.lost,
    )


def write_json(path, value, *, exclusive=False):
    with path.open("x" if exclusive else "w", encoding="utf-8", newline="\n") as output:
        json.dump(value, output, indent=2, allow_nan=False)
        output.write("\n")


def summarize(directory):
    metadata = json.loads((directory / "ledger.json").read_text(encoding="utf-8"))
    data = {
        case["run_id"]: json.loads(
            (directory / (case["run_id"] + ".json")).read_text(encoding="utf-8")
        )
        for case in metadata["runs"]
        if (directory / (case["run_id"] + ".json")).exists()
    }
    rows = []
    for pair in metadata["pairs"]:
        if pair["left"] not in data or pair["right"] not in data:
            rows.append(dict(pair, classification="NOT_EXECUTED", check_pass=False))
            continue
        left, right = data[pair["left"]], data[pair["right"]]
        outcome = compare(left, right, pair["expected"])
        rows.append(
            dict(
                pair,
                **{k: v for k, v in outcome.items() if k != "expected"},
                first_difference=first_difference(left.get("projection"), right.get("projection")),
            )
        )
    controls = []
    reference = data.get("core-normal-10400-TAN")
    if reference:
        for name in load_plan()["synthetic_controls"]:
            altered = copy.deepcopy(reference)
            if name == "delete_commit":
                transitions = altered["projection"]["transitions"]
                index = next(i for i, t in enumerate(transitions) if t["transition"]["id"] == "T15")
                del transitions[index]
            else:
                altered["projection"]["transitions"][0]["misses"][0] += 1
            result = compare(reference, altered, "MATCH")
            controls.append(
                dict(
                    name=name,
                    synthetic=True,
                    original_run=reference["run_id"],
                    detected=result["classification"] == "COUNTEREXAMPLE",
                    first_difference=first_difference(
                        reference["projection"], altered["projection"]
                    ),
                    mutated_projection=altered["projection"],
                )
            )
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with (directory / "comparisons.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    write_json(directory / "synthetic_controls.json", controls)
    summary = dict(
        runs=len(data),
        planned_runs=len(metadata["runs"]),
        comparisons=len(rows),
        classifications=dict(Counter(r["classification"] for r in rows)),
        independent_conformance=dict(Counter(r["conformance"]["status"] for r in data.values())),
        failed_checks=[r["pair_id"] for r in rows if not r["check_pass"]],
        synthetic_controls_detected=sum(c["detected"] for c in controls),
        run_failures={
            name: r["conformance"]
            for name, r in data.items()
            if r["conformance"]["status"] == "FAIL"
        },
    )
    write_json(directory / "summary.json", summary)
    return summary


async def execute(directory, phase):
    directory.mkdir(parents=True, exist_ok=True)
    ledger_path = directory / "ledger.json"
    identity = source_identity()
    if not ledger_path.exists():
        runs, pairs = roster()
        ledger = dict(
            version="DEC12-v1.0",
            frozen_utc=datetime.now(UTC).isoformat(),
            accepted_baseline=BASELINE,
            source_identity=identity,
            plan_sha256=hashlib.sha256(PLAN.read_bytes()).hexdigest(),
            specification_sha256=hashlib.sha256(SPEC.read_bytes()).hexdigest(),
            environment=dict(os=platform.platform(), python=sys.version),
            runs=[dict(case, status="PLANNED") for case in runs],
            pairs=pairs,
        )
        write_json(ledger_path, ledger, exclusive=True)
    else:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        if ledger["source_identity"] != identity:
            raise RuntimeError(
                "Source identity changed: preserve prior runs and review before continuation"
            )
    private = ROOT / "evidence/local/phase10"
    private.mkdir(parents=True, exist_ok=True)
    for entry in ledger["runs"]:
        if (entry["layer"] == "live") != (phase == "live") or entry["status"] != "PLANNED":
            continue
        path = directory / (entry["run_id"] + ".json")
        if path.exists():
            raise RuntimeError("Unreconciled existing attempt; never overwrite")
        entry.update(status="RUNNING", started_utc=datetime.now(UTC).isoformat())
        write_json(ledger_path, ledger)
        case = {k: entry[k] for k in ("run_id", "layer", "profile", "seed", "order")}
        try:
            if case["layer"] == "core":
                result = core_trace(case)
            elif case["layer"] == "actor":
                result = await actor_trace(case)
            else:
                result = await live_trace(case, private)
        except Exception as error:
            result = dict(
                run_id=case["run_id"],
                case=case,
                complete=False,
                input_signature=None,
                projection=None,
                conformance={"status": "FAIL", "errors": [type(error).__name__]},
            )
        result.update(source_identity=identity)
        write_json(path, result, exclusive=True)
        entry.update(
            status="COMPLETE" if result["complete"] else "FAILED",
            ended_utc=datetime.now(UTC).isoformat(),
        )
        write_json(ledger_path, ledger)
        print(entry["run_id"], result["conformance"]["status"], flush=True)
    return summarize(directory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("controlled", "live", "compare"), required=True)
    parser.add_argument("--directory", type=Path, default=ROOT / "experiments/results/phase10_v1")
    args = parser.parse_args()
    result = (
        summarize(args.directory)
        if args.phase == "compare"
        else asyncio.run(execute(args.directory, args.phase))
    )
    print(json.dumps({k: v for k, v in result.items() if k != "run_failures"}, indent=2))
    return int(bool(result["run_failures"]))


if __name__ == "__main__":
    raise SystemExit(main())
