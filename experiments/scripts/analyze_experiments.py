"""Reproduce DEC-11 run-level summaries and figures from retained observations."""

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import random
import statistics as st
from collections import Counter
from itertools import chain
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCENARIOS = ("N", "B", "F", "C", "L", "M", "R", "A")
LATENCIES = (
    "round_ms",
    "collection_ms",
    "compute_ms",
    "compute_stage_ms",
    "rest_ms",
    "exposure_ms",
    "cutoff_lateness_ms",
    "open_lateness_ms",
)
AGES = ("snapshot_age_seconds", "sensor_age_seconds")
SCALARS = (
    "publication_ratio",
    "missingness",
    "degradation_s",
    "recovery_s",
    "episode_duration_s",
    "breach_response_lateness_ms",
)
METRICS = LATENCIES + AGES + SCALARS
SEED, RESAMPLES = 9021109, 2000


def percentile(values, p):
    values = sorted(values)
    if not values:
        return None
    index = (len(values) - 1) * p
    lo, hi = math.floor(index), math.ceil(index)
    return values[lo] + (values[hi] - values[lo]) * (index - lo)


def describe(values):
    values = sorted(values)
    return {
        "valid": len(values),
        "mean": st.mean(values) if values else None,
        "median": st.median(values) if values else None,
        "sd": st.stdev(values) if len(values) > 1 else None,
        "iqr": percentile(values, 0.75) - percentile(values, 0.25) if values else None,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
        "p95": values[math.ceil(0.95 * len(values)) - 1] if values else None,
    }


def interval(block_values):
    """Resample complete planned block IDs, never slots; retain missing blocks."""
    if sum(v is not None for v in block_values) < 6:
        return None, None
    rng = random.Random(SEED)
    samples = []
    for _ in range(RESAMPLES):
        sampled = [block_values[rng.randrange(len(block_values))] for _ in block_values]
        valid = [v for v in sampled if v is not None]
        if valid:
            samples.append(st.mean(valid))
    return percentile(samples, 0.025), percentile(samples, 0.975)


def number(value):
    return float(value) if value not in ("", None) else None


def rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def write_csv(path, values):
    if not values:
        path.write_text("", encoding="utf-8")
        return
    keys = list(dict.fromkeys(k for row in values for k in row))
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, keys, lineterminator="\n")
        writer.writeheader()
        writer.writerows(values)


def diagnostics(events):
    """Owner admission order and boundary margins, without producer-time substitution."""
    admitted = {}
    all_admissions = []
    releases = []
    session = next(
        (e["session"] for e in events if e["kind"] == "transition" and e["session"]), None
    )
    for event in events:
        if event["kind"] == "admission" and 3 <= event["reading"]["slot_id"] <= 32:
            all_admissions.append(event)
            if event["transition_id"] == "T05":
                admitted.setdefault(event["reading"]["slot_id"], {}).setdefault(
                    event["reading"]["sensor_id"], event
                )
        if event["kind"] == "sensor" and 3 <= event["reading"]["slot_id"] <= 32:
            releases.append(event)
    result = {
        "admitted_complete_slots": sum(len(v) == 3 for v in admitted.values()),
        "target_A_order_slots": sum(
            list(v) == ["noise", "air_quality", "traffic"] for v in admitted.values()
        ),
        "rejected_reading_events": sum(e["transition_id"] == "T90" for e in all_admissions),
    }
    transitions = [e for e in events if e["kind"] == "transition"]
    for tid in ("T06", "T07", "T10", "T13", "T14", "T16", "T17", "T19", "T90"):
        result["count_" + tid] = sum(e["transition"]["id"] == tid for e in transitions)
    for name in ("PUBLISHED", "SILENT", "SCHEDULER_LATE", "PUBLISH_FAILED"):
        result["sensor_" + name.lower()] = sum(e["outcome"] == name for e in releases)
    if session:
        for k in (8, 9, 10):
            first = next(
                (
                    e
                    for e in all_admissions
                    if e["reading"]["slot_id"] == k and e["reading"]["sensor_id"] == "air_quality"
                ),
                None,
            )
            result[f"air_{k}_admission_minus_C_ms"] = (
                (first["time"] - (session["origin"] + k * session["delta"] + session["window"]))
                * 1000
                if first
                else None
            )
            result[f"air_{k}_admission_result"] = (
                first["transition_id"] if first else "NOT_OBSERVED"
            )
    return result


def analyze(dataset):
    metadata = json.loads((dataset / "metadata.json").read_text())
    assert metadata["protocol"] == "DEC11-v1.0"
    assert len(metadata["runs"]) == len({r["run_id"] for r in metadata["runs"]}) == 98
    for block in range(12):
        selected = [r for r in metadata["runs"] if not r["pilot"] and r["block"] == block]
        assert {r["scenario"] for r in selected} == set(SCENARIOS) and len(selected) == 8
        assert all(r["seed"] == 4200 + 100 * block for r in selected)
    for revision in metadata["acquisition_revisions"]:
        assert (
            hashlib.sha256((dataset / revision["archive"]).read_bytes()).hexdigest()
            == revision["archive_sha256"]
        )
    module = importlib.util.spec_from_file_location(
        "rows", ROOT / "src/smart_city/experiments/records.py"
    )
    records = importlib.util.module_from_spec(module)
    module.loader.exec_module(records)
    run_stats, accounting, cached, checks = [], [], {}, []
    for spec in metadata["runs"]:
        if spec["pilot"]:
            continue
        directory = dataset / spec["run_id"]
        slots, sensors, http, events = [], [], [], []
        if (directory / "events.jsonl").exists():
            assert spec["source_sha256"] == metadata.get(
                "active_source_sha256", metadata["source_sha256"]
            )
            events = [
                json.loads(line) for line in (directory / "events.jsonl").read_text().splitlines()
            ]
            http, slots, sensors = (
                rows(directory / n) for n in ("http.csv", "slots.csv", "sensors.csv")
            )
            derived_slots, derived_sensors, derived_summary = records.derive(
                events,
                [
                    {
                        k: number(v) if k in ("start", "end", "status", "snapshot_slot") else v
                        for k, v in r.items()
                    }
                    for r in http
                ],
                spec["scenario"],
                "COMPLETE" if spec["status"] == "COMPLETE" else "FAILURE",
                spec.get("end_time"),
                spec.get("telemetry_lost", 0),
            )
            mismatches = []
            for stored, derived in chain(
                zip(slots, derived_slots, strict=True), zip(sensors, derived_sensors, strict=True)
            ):
                for key, value in derived.items():
                    if value is None:
                        good = stored[key] == ""
                    elif isinstance(value, bool):
                        good = stored[key] == str(value)
                    elif isinstance(value, (int, float)):
                        good = math.isclose(float(stored[key]), value, rel_tol=1e-12, abs_tol=1e-9)
                    else:
                        good = stored[key] == value
                    if not good:
                        mismatches.append(f"{stored['slot']}:{key}")
            summary_mismatches = sum(
                not (
                    math.isclose(spec[k], v, rel_tol=1e-12, abs_tol=1e-9)
                    if isinstance(v, (int, float)) and spec.get(k) is not None
                    else spec.get(k) == v
                )
                for k, v in derived_summary.items()
            )
            commit_ids = [
                (e["transition"]["epoch"], e["transition"]["slot"])
                for e in events
                if e["kind"] == "transition" and e["transition"]["id"] == "T15"
            ]
            checks.append(
                {
                    "run_id": spec["run_id"],
                    "slot_rows": len(slots),
                    "sensor_rows": len(sensors),
                    "formula_mismatches": len(mismatches),
                    "summary_mismatches": summary_mismatches,
                    "unique_commits": len(commit_ids) == len(set(commit_ids)),
                    "summary_commits_match": derived_summary["commits"] == spec["commits"],
                    "sensor_rows_match": len(derived_sensors) == len(sensors),
                    "negative_latency_count": sum(
                        number(s[m]) < 0 for s in slots for m in LATENCIES if s[m]
                    ),
                    "nonfresh_commits": sum(
                        s["status"] == "SUCCEEDED" and s["data_quality"] != "COMPLETE"
                        for s in slots
                    ),
                }
            )
            if mismatches:
                raise ValueError(f"Derived/raw mismatch {spec['run_id']}: {mismatches[:3]}")
        cached[spec["run_id"]] = (slots, sensors, http, events)
        base = {k: spec[k] for k in ("run_id", "scenario", "block", "seed", "status")}
        account = {
            **base,
            **{
                k: spec.get(k)
                for k in (
                    "reason",
                    "commits",
                    "sealed",
                    "complete",
                    "telemetry_lost",
                    "publication_ratio",
                    "opened_ratio",
                    "complete_ratio",
                    "missingness",
                    "cutoff_coverage",
                    "degradation_s",
                    "degradation_status",
                    "degradation_cause",
                    "degradation_followup_s",
                    "recovery_s",
                    "recovery_status",
                    "followup_s",
                    "episode_duration_s",
                    "breach_response_lateness_ms",
                    "gate_invoked",
                    "started_utc",
                    "finished_utc",
                )
            },
        }
        account.update(diagnostics(events))
        account["raw_present"] = bool(slots)
        account["scored_committed_not_http_seen"] = sum(
            s["scored"] == "True" and s["status"] == "SUCCEEDED" and not s["H"] for s in slots
        )
        account["http_errors"] = sum(r.get("status") not in ("200", "503") for r in http)
        account["http_initial_503"] = any(r.get("status") == "503" for r in http)
        intervals = [
            float(b["start"]) - float(a["start"]) for a, b in zip(http, http[1:], strict=False)
        ]
        account["poll_interval_mean_ms"] = st.mean(intervals) * 1000 if intervals else None
        account["poll_interval_max_ms"] = max(intervals) * 1000 if intervals else None
        account["poll_response_p95_ms"] = describe(
            [(float(r["end"]) - float(r["start"])) * 1000 for r in http]
        )["p95"]
        account["quantized_compute_observations"] = sum(
            s["scored"] == "True"
            and s["compute_ms"] != ""
            and float(s["compute_ms"]) / 1000 <= metadata["clock"]["resolution"]
            for s in slots
        )
        accounting.append(account)
        for metric in METRICS:
            source = sensors if metric == "sensor_age_seconds" else slots
            field = "age_seconds" if metric == "sensor_age_seconds" else metric
            observations = (
                ([spec[metric]] if spec.get(metric) is not None else [])
                if metric in SCALARS
                else [number(r[field]) for r in source if r["scored"] == "True" and r[field]]
            )
            # Lost telemetry is reported as UNKNOWN; reliable raw observations remain retained.
            if spec["status"] == "UNKNOWN":
                observations = []
            planned = 1 if metric in SCALARS else 90 if source is sensors else 30
            run_stats.append(
                {
                    **base,
                    "metric": metric,
                    "unit": (
                        "ratio"
                        if metric in ("publication_ratio", "missingness")
                        else "s"
                        if metric in AGES or metric.endswith("_s")
                        else "ms"
                    ),
                    "planned": planned,
                    "na": planned - len(observations),
                    **describe(observations),
                }
            )
    summaries, pairs = [], []
    for scenario in SCENARIOS:
        for metric in METRICS:
            found = {
                r["block"]: r
                for r in run_stats
                if r["scenario"] == scenario and r["metric"] == metric
            }
            values = [found[b]["mean"] for b in range(12)]
            low, high = interval(values)
            summaries.append(
                {
                    "scenario": scenario,
                    "metric": metric,
                    "primary_mean": describe([v for v in values if v is not None])["mean"],
                    "valid_runs": sum(v is not None for v in values),
                    "planned_runs": 12,
                    "valid_observations": sum(r["valid"] for r in found.values()),
                    "planned_observations": sum(r["planned"] for r in found.values()),
                    "ci_low": low,
                    "ci_high": high,
                    "between_run_sd": describe([v for v in values if v is not None])["sd"],
                }
            )
            if scenario != "N":
                normal = {
                    r["block"]: r["mean"]
                    for r in run_stats
                    if r["scenario"] == "N" and r["metric"] == metric
                }
                diffs = [
                    values[b] - normal[b]
                    if values[b] is not None and normal[b] is not None
                    else None
                    for b in range(12)
                ]
                low, high = interval(diffs)
                pairs.append(
                    {
                        "scenario": scenario,
                        "metric": metric,
                        "fault_minus_N": describe([d for d in diffs if d is not None])["mean"],
                        "usable_pairs": sum(d is not None for d in diffs),
                        "missing_pairs": sum(d is None for d in diffs),
                        "ci_low": low,
                        "ci_high": high,
                    }
                )
    return metadata, run_stats, accounting, summaries, pairs, checks, cached


def figures(output, stats, accounting, summaries, cached):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    matplotlib.rcParams.update({"svg.hashsalt": "DEC11-v1.0", "font.size": 9})

    def save(fig, name):
        fig.savefig(output / (name + ".png"), dpi=150, metadata={"Software": "DEC11 analysis"})
        svg = io.StringIO()
        fig.savefig(svg, format="svg", metadata={"Date": None, "Creator": "DEC11 analysis"})
        (output / (name + ".svg")).write_text(
            svg.getvalue().rstrip("\r\n") + "\n", encoding="utf-8", newline="\n"
        )
        plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(12, 4), layout="constrained")
    for ax, metric in zip(axes, ("round_ms", "compute_ms", "rest_ms"), strict=True):
        for i, scenario in enumerate(SCENARIOS):
            values = [
                r["mean"]
                for r in stats
                if r["scenario"] == scenario and r["metric"] == metric and r["mean"] is not None
            ]
            ax.scatter([i + (j - 5.5) * 0.025 for j in range(len(values))], values, s=12, alpha=0.7)
            s = next(s for s in summaries if s["scenario"] == scenario and s["metric"] == metric)
            if s["primary_mean"] is not None:
                ax.scatter(i, s["primary_mean"], color="black", marker="D", s=18)
                if s["ci_low"] is not None:
                    ax.vlines(i, s["ci_low"], s["ci_high"], color="black", linewidth=2)
        labels = [
            s
            + "\nn="
            + str(
                next(
                    r["valid_runs"]
                    for r in summaries
                    if r["scenario"] == s and r["metric"] == metric
                )
            )
            for s in SCENARIOS
        ]
        ax.set(xticks=range(8), xticklabels=labels, ylabel="ms", title=metric)
        ax.grid(axis="y", alpha=0.2)
    fig.suptitle(
        "Synthetic local Windows runs: run means, equal-weight mean and exploratory 95% CI\n"
        "Coverage and failure accounting: run_statistics.csv / run_accounting.csv"
    )
    save(fig, "latency")

    fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
    for i, scenario in enumerate(SCENARIOS):
        for shift, key, color in (
            (-0.12, "publication_ratio", "tab:blue"),
            (0.12, "missingness", "tab:orange"),
        ):
            values = [
                r[key] for r in accounting if r["scenario"] == scenario and r[key] is not None
            ]
            ax.scatter(
                [i + shift] * len(values),
                values,
                color=color,
                alpha=0.5,
                s=20,
                label=key if i == 0 else None,
            )
    ax.set(
        xticks=range(8),
        xticklabels=SCENARIOS,
        ylabel="Dimensionless ratio",
        ylim=(-0.03, 1.03),
        title=(
            "Synthetic local runs; publication / 30 planned slots; "
            "unusable / observed sensor-cutoffs"
        ),
    )
    ax.legend()
    save(fig, "ratios")

    fig, axes = plt.subplots(4, 2, figsize=(12, 11), layout="constrained")
    for ax, scenario in zip(axes.flat, SCENARIOS, strict=True):
        example = next(
            (
                r
                for r in accounting
                if r["scenario"] == scenario
                and r["status"] == "COMPLETE"
                and r["telemetry_lost"] == 0
            ),
            None,
        )
        if example is None:
            ax.set_title(scenario + ": no protocol-valid example")
            continue
        slots, sensors, http, events = cached[example["run_id"]]
        origin = next(
            e["session"]["origin"] for e in events if e["kind"] == "transition" and e["session"]
        )
        scored = [s for s in slots if s["scored"] == "True"]
        ax.plot(
            [float(s["K"]) - origin if s["K"] else math.nan for s in scored],
            [
                number(s["snapshot_age_seconds"]) if s["snapshot_age_seconds"] else math.nan
                for s in scored
            ],
            label="Snapshot age at K",
            color="black",
        )
        for sensor in ("traffic", "air_quality", "noise"):
            data = [s for s in sensors if s["scored"] == "True" and s["sensor"] == sensor]
            ax.plot(
                [int(s["slot"]) + 0.8 for s in data],
                [number(s["age_seconds"]) if s["age_seconds"] else math.nan for s in data],
                label=sensor,
                alpha=0.7,
            )
        owner_changes = []
        for event in events:
            if event["kind"] == "transition":
                flag = event["transition"]["destination"] == "DEGRADED" or event["recovery_pending"]
                if not owner_changes or flag != owner_changes[-1][1]:
                    owner_changes.append((event["transition"]["observed_at"] - origin, flag))
        owner_changes.append((33.5, False))
        for (start, flag), (end, _) in zip(owner_changes, owner_changes[1:], strict=False):
            if flag:
                ax.axvspan(start, end, color="red", alpha=0.07)
        ax.set(
            title=example["run_id"] + " (first complete retained run in condition)",
            xlabel="Time since t0, s (red: owner DEGRADED/recovery pending)",
            ylabel="Age, s",
            xlim=(3, 33),
        )
        ax.set_ylim(bottom=0)
        colors = {"OK": "green", "WARNING": "orange", "DEGRADED": "red", "RECOVERING": "purple"}
        changes = []
        for response in http:
            health = response.get("health", "")
            if not changes or health != changes[-1][1]:
                changes.append((float(response["end"]) - origin, health))
        changes.append((33, ""))
        for (start, health), (end, _) in zip(changes, changes[1:], strict=False):
            if health and end > 3 and start < 33:
                ax.axvspan(
                    max(3, start),
                    min(33, end),
                    ymin=0,
                    ymax=0.04,
                    color=colors.get(health, "gray"),
                    alpha=0.8,
                )
    axes[0, 0].legend(fontsize=7)
    fig.suptitle(
        "Synthetic local host: precommit snapshot and sensor ages; absent observations leave gaps\n"
        "Bottom band: HTTP-observed health; green OK, orange WARNING, red DEGRADED, "
        "purple RECOVERING, gray unavailable"
    )
    save(fig, "ages_health")

    fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
    recovery_labels = []
    for i, scenario in enumerate(SCENARIOS):
        data = [r for r in accounting if r["scenario"] == scenario]
        for j, r in enumerate(data):
            x = i + (j - 5.5) * 0.025
            if r["recovery_status"] == "OBSERVED":
                ax.scatter(x, r["recovery_s"], color="tab:green", s=16)
            elif r["recovery_status"] == "RIGHT_CENSORED":
                ax.scatter(x, r["followup_s"], color="tab:orange", marker=">", s=24)
            elif r["recovery_status"] not in ("NOT_APPLICABLE", None):
                if r["followup_s"] is not None:
                    ax.scatter(x, r["followup_s"], color="tab:red", marker="x", s=24)
                else:
                    ax.scatter(
                        x,
                        -0.12,
                        color="tab:red",
                        marker="x",
                        s=24,
                        transform=ax.get_xaxis_transform(),
                        clip_on=False,
                    )
        counts = Counter(r["recovery_status"] for r in data)
        recovery_labels.append(
            f"{scenario}\n{counts['OBSERVED']} events; {counts['RIGHT_CENSORED']} cens.\n"
            f"{counts['NOT_APPLICABLE']} N/A; {counts['FAILURE'] + counts['UNKNOWN']} fail/unk."
        )
    ax.set(
        xticks=range(8),
        xticklabels=recovery_labels,
        ylabel="Seconds since scheduled restoration",
        title="Synthetic local recovery: T15 events; > censor follow-up; x failure/unknown",
    )
    ax.tick_params(axis="x", labelsize=8)
    save(fig, "recovery")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="experiments/results/phase09_v1")
    args = parser.parse_args()
    dataset = Path(args.dataset)
    metadata, stats, accounting, summaries, pairs, checks, cached = analyze(dataset)
    output = dataset / "analysis"
    output.mkdir(exist_ok=True)
    for name, value in (
        ("run_statistics", stats),
        ("run_accounting", accounting),
        ("scenario_summary", summaries),
        ("paired_comparisons", pairs),
        ("data_checks", checks),
    ):
        write_csv(output / (name + ".csv"), value)
    failures = [
        r
        for r in checks
        if r["formula_mismatches"]
        or r["summary_mismatches"]
        or not r["unique_commits"]
        or not r["summary_commits_match"]
        or not r["sensor_rows_match"]
        or r["negative_latency_count"]
        or r["nonfresh_commits"]
    ]
    if failures:
        raise ValueError(f"Raw data checks failed: {failures}")
    figures(output, stats, accounting, summaries, cached)

    def digest(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    raw_hashes = {
        p.relative_to(dataset).as_posix(): digest(p)
        for p in sorted(dataset.rglob("*"))
        if p.is_file() and output not in p.parents
    }
    import matplotlib

    summary = {
        "protocol": "DEC11-v1.0",
        "primary": "equal-weight mean of valid run means",
        "bootstrap": {
            "seed": SEED,
            "resamples": RESAMPLES,
            "unit": "whole seed block",
            "minimum_usable_blocks": 6,
        },
        "main_runs": len(accounting),
        "statuses": dict(Counter(r["status"] for r in accounting)),
        "pilots_excluded": 2,
        "analysis_sha256": digest(Path(__file__)),
        "acquisition_sha256": metadata.get("active_source_sha256", metadata["source_sha256"]),
        "matplotlib": matplotlib.__version__,
        "raw_sha256": raw_hashes,
        "checks": {"runs_with_raw": len(checks), "failures": len(failures)},
        "output_sha256": {
            p.name: digest(p)
            for p in sorted(output.iterdir())
            if p.is_file() and p.name != "summary.json"
        },
    }
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({k: summary[k] for k in ("main_runs", "statuses", "checks")}))


if __name__ == "__main__":
    main()
