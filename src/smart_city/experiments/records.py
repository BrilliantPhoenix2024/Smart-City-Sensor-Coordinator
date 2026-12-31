"""Pure DEC-11 row derivation. Missing observations stay missing, never zero latency."""

import csv
import json
from pathlib import Path

SCENARIOS = ("N", "B", "F", "C", "L", "M", "R", "A")
RESTORATION = {"B": 11, "F": 9, "C": 10, "L": 15, "M": 15, "R": 13}
SCORED = range(3, 33)


def write_json(path, value):
    Path(path).write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n"
    )


def write_csv(path, rows):
    if not rows:
        Path(path).write_text("", encoding="utf-8")
        return
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=keys, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def derive(events, http, scenario, run_status, end_time, lost):
    transitions = [e for e in events if e["kind"] == "transition"]
    session = next((e["session"] for e in transitions if e["session"]), None)
    slots, sensors = [], []
    for k in range(33):
        ts = [e for e in transitions if e["transition"]["slot"] == k]
        by_id = {e["transition"]["id"]: e for e in ts}
        opened = by_id.get("T04")
        cutoff = next(
            (e for e in ts if e["transition"]["id"] in ("T06", "T07", "T08", "T09", "T10")), None
        )
        commit = by_id.get("T15")
        result = next((e["result"] for e in reversed(ts) if e["result"]), None)
        phases = {
            e["kind"]: e["time"]
            for e in events
            if e["kind"] in ("F_START", "F_END", "F_ERROR") and e["operation"]["slot"] == k
        }
        start = session["origin"] + k * session["delta"] if session else None
        cuttime = cutoff["transition"]["observed_at"] if cutoff else None
        p = commit["snapshot"]["committed_at"] if commit else None
        ev = by_id.get("T11") or by_id.get("T12")
        h = next(
            (
                r["end"]
                for r in http
                if r["status"] == 200
                and r.get("epoch") == (session["epoch"] if session else None)
                and r.get("snapshot_slot") == k
            ),
            None,
        )
        outcome = (
            "SUCCEEDED"
            if commit
            else "UNCONFIRMED"
            if "T17" in by_id
            else "FAILED"
            if "T16" in by_id
            else "SUPPRESSED"
            if result
            else "UNRESOLVED"
            if opened
            else "NO_SESSION"
            if not session
            else "NOT_OPENED"
        )
        row = {
            "slot": k,
            "scored": k in SCORED,
            "epoch": session["epoch"] if session else None,
            "status": outcome,
            "S": start,
            "C": start + session["window"] if session else None,
            "E": start + session["delta"] if session else None,
            "O": opened["transition"]["observed_at"] if opened else None,
            "K": cuttime,
            "F0": phases.get("F_START"),
            "F1": phases.get("F_END"),
            "V": ev["transition"]["observed_at"] if ev else None,
            "P": p,
            "H": h,
            "data_quality": cutoff["result"]["data_quality"]
            if cutoff and cutoff["result"]
            else result["data_quality"]
            if result
            else None,
            "round_ms": 1000 * (p - start) if p is not None else None,
            "round_na": None if p is not None else outcome,
            "collection_ms": 1000 * (cuttime - start) if cuttime is not None else None,
            "collection_na": None if cutoff else "NO_RECORDED_CUTOFF",
            "cutoff_lateness_ms": 1000 * (cuttime - start - session["window"]) if cutoff else None,
            "open_lateness_ms": 1000 * (opened["transition"]["observed_at"] - start)
            if opened
            else None,
            "compute_ms": 1000 * (phases["F_END"] - phases["F_START"])
            if "F_END" in phases
            else None,
            "compute_stage_ms": 1000 * (ev["transition"]["observed_at"] - cuttime) if ev else None,
            "compute_na": None if "F_END" in phases else "NO_SUCCESSFUL_EVALUATION",
            "failed_compute_attempt_ms": 1000 * (phases["F_ERROR"] - phases["F_START"])
            if "F_ERROR" in phases
            else None,
            "rest_ms": 1000 * (h - start) if p is not None and h is not None else None,
            "exposure_ms": 1000 * (h - p) if p is not None and h is not None else None,
            "rest_na": None
            if p is not None and h is not None
            else "COMMITTED_NOT_OBSERVED"
            if p is not None
            else outcome,
            "sealed": cutoff is not None,
            "snapshot_source_slot": cutoff["snapshot"]["slot"]
            if cutoff and cutoff["snapshot"]
            else None,
            "snapshot_age_slots": k - cutoff["snapshot"]["slot"]
            if cutoff and cutoff["snapshot"]
            else None,
            "snapshot_age_seconds": cuttime
            - (session["origin"] + cutoff["snapshot"]["slot"] * session["delta"])
            if cutoff and cutoff["snapshot"]
            else None,
            "snapshot_age_na": None if cutoff and cutoff["snapshot"] else "NO_OBSERVED_SNAPSHOT",
        }
        slots.append(row)
        if cutoff:
            for d, misses in zip(cutoff["sensors"], cutoff["misses"], strict=True):
                source = d["source_slot"]
                sensors.append(
                    {
                        "slot": k,
                        "scored": k in SCORED,
                        "sensor": d["sensor_id"],
                        "epoch": session["epoch"],
                        "freshness": d["reason"],
                        "status": d["status"],
                        "misses": misses,
                        "source_slot": source,
                        "age_slots": k - source if source is not None else None,
                        "age_seconds": start
                        + session["window"]
                        - (session["origin"] + source * session["delta"])
                        if source is not None
                        else None,
                        "age_na": None if source is not None else "NO_PRIOR_USABLE_READING",
                    }
                )
    scored = [s for s in slots if s["scored"]]
    commits = sum(s["status"] == "SUCCEEDED" for s in scored)
    sealed = sum(s["sealed"] for s in scored)
    complete = sum(s["data_quality"] == "COMPLETE" for s in scored)
    unusable = sum(s["freshness"] != "FRESH" for s in sensors if s["scored"])
    summary = {
        "status": "UNKNOWN" if lost else run_status,
        "telemetry_lost": lost,
        "commits": commits,
        "sealed": sealed,
        "complete": complete,
        "publication_ratio": commits / 30 if not lost else None,
        "opened_ratio": commits / sum(s["O"] is not None for s in scored)
        if any(s["O"] is not None for s in scored) and not lost
        else None,
        "complete_ratio": commits / complete if complete and not lost else None,
        "missingness": unusable / (3 * sealed) if sealed and not lost else None,
        "cutoff_coverage": sealed / 30,
        "degradation_s": None,
        "recovery_s": None,
        "degradation_status": "NOT_APPLICABLE",
        "recovery_status": "NOT_APPLICABLE",
        "followup_s": None,
        "degradation_followup_s": None,
        "episode_duration_s": None,
        "breach_response_lateness_ms": None,
        "degradation_cause": None,
    }
    # On telemetry loss, only the reliably retained prefix is follow-up evidence.
    reliable_end = end_time
    if lost:
        reliable_end = max((e["transition"]["observed_at"] for e in transitions), default=None)
    if session and scenario in RESTORATION:
        onset, restore = (
            session["origin"] + 8 * session["delta"],
            session["origin"] + RESTORATION[scenario] * session["delta"],
        )
        before = [e for e in transitions if e["transition"]["observed_at"] < onset]
        already = before and before[-1]["transition"]["destination"] == "DEGRADED"
        degraded = next(
            (
                e
                for e in transitions
                if e["transition"]["destination"] == "DEGRADED"
                and e["transition"]["source"] != "DEGRADED"
                and e["transition"]["observed_at"] >= onset
            ),
            None,
        )
        if already:
            summary["degradation_status"] = "ALREADY_DEGRADED"
        elif degraded:
            summary["degradation_s"] = degraded["transition"]["observed_at"] - onset
            summary["degradation_status"] = "OBSERVED"
            summary["degradation_cause"] = (
                degraded["transition"]["id"] + ":" + degraded["transition"]["reason"]
            )
            if degraded["transition"]["id"] == "T07":
                breach = (
                    session["origin"]
                    + degraded["transition"]["slot"] * session["delta"]
                    + session["window"]
                )
                summary["breach_response_lateness_ms"] = 1000 * (
                    degraded["transition"]["observed_at"] - breach
                )
        else:
            summary["degradation_status"] = (
                "RIGHT_CENSORED" if run_status == "COMPLETE" and not lost else summary["status"]
            )
        summary["degradation_followup_s"] = (
            max(0, reliable_end - onset) if reliable_end is not None else None
        )
        needed = already or (degraded and degraded["transition"]["observed_at"] < restore)
        if needed:
            recovery = next(
                (
                    e
                    for e in transitions
                    if e["transition"]["id"] == "T15" and e["transition"]["observed_at"] >= restore
                ),
                None,
            )
            summary["recovery_status"] = (
                "OBSERVED"
                if recovery
                else "RIGHT_CENSORED"
                if run_status == "COMPLETE" and not lost
                else summary["status"]
            )
            summary["recovery_s"] = (
                recovery["transition"]["observed_at"] - restore if recovery else None
            )
            summary["followup_s"] = (
                max(0, reliable_end - restore) if reliable_end is not None else None
            )
            if recovery and degraded:
                summary["episode_duration_s"] = (
                    recovery["transition"]["observed_at"] - degraded["transition"]["observed_at"]
                )
    if not session:
        summary["degradation_status"] = summary["recovery_status"] = "FAILURE"
    return slots, sensors, summary
