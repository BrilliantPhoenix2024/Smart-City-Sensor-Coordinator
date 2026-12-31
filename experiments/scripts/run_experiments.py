"""DEC-11 serial campaign. Never overwrite an attempted run or retry it selectively."""

import argparse
import asyncio
import hashlib
import http.client
import importlib.metadata
import json
import os
import platform
import random
import socket
import subprocess
import sys
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "915a704986430f614d88cc2414ff67f07a97f715"
IDS = ("N", "B", "F", "C", "L", "M", "R", "A")


def identity():
    paths = sorted(ROOT.glob("src/**/*.py")) + [
        Path(__file__),
        ROOT / "docs/experiments/phase_09_experimental_plan.md",
        ROOT / "requirements-runtime.lock",
        ROOT / "requirements-dev.lock",
        ROOT / "pyproject.toml",
        ROOT / "docs/protocols/sensor_reading.schema.json",
        ROOT / "infrastructure/mosquitto.conf",
    ]
    digest = hashlib.sha256()
    for path in paths:
        digest.update(
            path.relative_to(ROOT).as_posix().encode() + b"\0" + path.read_bytes() + b"\0"
        )
    return digest.hexdigest()


def ram_bytes():
    if sys.platform != "win32":
        return os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    import ctypes

    class Memory(ctypes.Structure):
        _fields_ = [
            ("length", ctypes.c_ulong),
            ("load", ctypes.c_ulong),
            *[
                (name, ctypes.c_ulonglong)
                for name in (
                    "physical",
                    "available",
                    "page",
                    "page_available",
                    "virtual",
                    "virtual_available",
                    "extended",
                )
            ],
        ]

    value = Memory()
    value.length = ctypes.sizeof(value)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(value)):
        return None
    return value.physical


def cpu_model():
    if sys.platform == "win32":
        import winreg

        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
        ) as key:
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    return platform.machine()


def schedule():
    result = [
        {"run_id": "P-N", "scenario": "N", "block": -1, "seed": 4199, "pilot": True},
        {"run_id": "P-L", "scenario": "L", "block": -1, "seed": 4199, "pilot": True},
    ]
    for block in range(12):
        order = list(IDS)
        random.Random(90211 + block).shuffle(order)
        for scenario in order:
            result.append(
                {
                    "run_id": f"B{block:02}-{scenario}",
                    "scenario": scenario,
                    "block": block,
                    "seed": 4200 + 100 * block,
                    "pilot": False,
                }
            )
    return result


def completed_record(spec, metrics, **details):
    """Final observations take precedence over a ledger's provisional status."""
    return {**spec, **metrics, **details}


def scenario_config(name):
    from smart_city.sensors.simulation import Scenario

    silent, delays = set(), []
    if name in ("F", "C", "L", "M", "R"):
        stop = {"F": 8, "C": 9, "L": 14, "M": 10, "R": 10}[name]
        silent.update(("air_quality", k) for k in range(8, stop + 1))
    if name == "M":
        silent.update(("noise", k) for k in range(9, 13))
        silent.update(("traffic", k) for k in range(12, 15))
    if name == "R":
        silent.add(("noise", 11))
    if name == "B":
        delays = [("air_quality", 8, 0.59), ("air_quality", 9, 0.60), ("air_quality", 10, 0.61)]
    if name == "A":
        delays = [
            (s, k, d)
            for k in range(3, 33)
            for s, d in (("noise", 0), ("air_quality", 0.02), ("traffic", 0.04))
        ]
    return Scenario(frozenset(silent), tuple(delays))


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def query(http_port):
    client = http.client.HTTPConnection("127.0.0.1", http_port, timeout=0.25)
    try:
        client.request("GET", "/city/status")
        r = client.getresponse()
        return r.status, json.loads(r.read())
    finally:
        client.close()


async def trial(spec, directory, broker_bin):
    import uvicorn

    from smart_city.api.app import create_app
    from smart_city.api.runtime import Config
    from smart_city.experiments.capture import Capture
    from smart_city.experiments.records import derive, write_csv, write_json

    capture = Capture()
    loop = asyncio.get_running_loop()
    broker_port, http_port = port(), port()
    while broker_port == http_port:
        http_port = port()
    config_path = directory / "broker.conf"
    config_path.write_text(
        (ROOT / "infrastructure/mosquitto.conf")
        .read_text()
        .replace("listener 1883 ", f"listener {broker_port} "),
        encoding="utf-8",
    )
    broker = None
    service = collector = None
    server = None
    status, reason, end_time = "FAILURE", "STARTUP_FAILURE", None
    gate_invoked = False

    async def gate(offer):
        nonlocal gate_invoked
        if spec["scenario"] == "R" and offer.operation.slot == 12:
            gate_invoked = True
            raise ValueError("DEC11 scheduled preparation failure")

    async def polls(stop):
        due = loop.time()
        sequence = 0
        while loop.time() < stop:
            await asyncio.sleep(max(0, due - loop.time()))
            start = loop.time()
            try:
                code, body = await asyncio.to_thread(query, http_port)
                snapshot = body.get("snapshot")
                row = {
                    "sequence": sequence,
                    "start": start,
                    "end": loop.time(),
                    "status": code,
                    "epoch": body.get("epoch"),
                    "owner_revision": body.get("owner_revision"),
                    "observed_slot": body.get("observed_slot"),
                    "snapshot_slot": snapshot["slot"] if snapshot else None,
                    "snapshot_is_current": body.get("snapshot_is_current"),
                    "snapshot_age_slots": body.get("snapshot_age_slots"),
                    "snapshot_age_seconds": body.get("snapshot_age_seconds"),
                    "health": body.get("health"),
                    "error": None,
                }
            except Exception as error:
                row = {
                    "sequence": sequence,
                    "start": start,
                    "end": loop.time(),
                    "status": None,
                    "error": type(error).__name__,
                }
            capture.response(row)
            sequence += 1
            due += 0.02
            if due < loop.time():
                due += (int((loop.time() - due) / 0.02) + 1) * 0.02

    try:
        # Broker logs are private local output; never copied to the distributable dataset.
        private = ROOT / "evidence/local/phase09"
        private.mkdir(parents=True, exist_ok=True)
        with (private / (spec["run_id"] + "-broker.log")).open("x") as log:
            broker = subprocess.Popen(
                [broker_bin, "-c", str(config_path)],
                stdout=log,
                stderr=log,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            async with asyncio.timeout(5):
                while True:
                    if broker.poll() is not None:
                        raise RuntimeError("Owned broker exited")
                    try:
                        reader, writer = await asyncio.open_connection("127.0.0.1", broker_port)
                        writer.close()
                        await writer.wait_closed()
                        del reader
                        break
                    except OSError:
                        await asyncio.sleep(0.02)
            app = create_app(
                Config(
                    broker_port=broker_port,
                    slots=33,
                    seed=spec["seed"],
                    scenario=scenario_config(spec["scenario"]),
                ),
                publication_gate=gate,
                capture=capture,
            )
            server = uvicorn.Server(
                uvicorn.Config(
                    app,
                    host="127.0.0.1",
                    port=http_port,
                    log_level="critical",
                    access_log=False,
                    http="h11",
                    ws="none",
                    loop="asyncio",
                    lifespan="on",
                    proxy_headers=False,
                    timeout_graceful_shutdown=2,
                )
            )
            service = asyncio.create_task(server.serve())
            async with asyncio.timeout(5):
                while not server.started:
                    if service.done():
                        raise RuntimeError("HTTP startup failed")
                    await asyncio.sleep(0.01)
            runtime = app.state.runtime
            # Collect the expected initial unavailable response as well as scored status.
            start = loop.time()
            code, body = await asyncio.to_thread(query, http_port)
            capture.response(
                {
                    "sequence": -1,
                    "start": start,
                    "end": loop.time(),
                    "status": code,
                    "epoch": body.get("epoch"),
                    "snapshot_slot": None
                    if body.get("snapshot") is None
                    else body["snapshot"]["slot"],
                }
            )
            async with asyncio.timeout(5):
                info = await asyncio.shield(runtime.session)
            stop = info.origin + 33 * info.delta + 0.5
            collector = asyncio.create_task(polls(stop))
            await collector
            end_time = loop.time()
            status, reason = "COMPLETE", None
            server.should_exit = True
            async with asyncio.timeout(8):
                await service
            assert runtime.owner.stopped.is_set() and runtime.publisher.stopped.is_set()
            assert all(s.stopped.is_set() for s in runtime.subscribers)
    except Exception as error:
        status = "FAILURE"
        reason = type(error).__name__
        end_time = loop.time()
    finally:
        if collector and not collector.done():
            collector.cancel()
            await asyncio.gather(collector, return_exceptions=True)
        if service and not service.done():
            server.should_exit = True
            try:
                async with asyncio.timeout(8):
                    await service
            except Exception:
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
    events = capture.serialize()
    slots, sensors, summary = derive(
        events, capture.http, spec["scenario"], status, end_time, capture.lost
    )
    for rows in (slots, sensors, capture.http):
        for row in rows:
            row["run_id"] = spec["run_id"]
    for serial, event in enumerate(events):
        event.update(run_id=spec["run_id"], serial=serial)
    with (directory / "events.jsonl").open("x", encoding="utf-8", newline="\n") as output:
        for event in events:
            output.write(json.dumps(event, allow_nan=False) + "\n")
    write_csv(directory / "slots.csv", slots)
    write_csv(directory / "sensors.csv", sensors)
    write_csv(directory / "http.csv", capture.http)
    summary = completed_record(
        spec,
        summary,
        reason=reason,
        gate_invoked=gate_invoked,
        end_time=end_time,
        event_count=len(events),
        http_count=len(capture.http),
        source_sha256=identity(),
    )
    if spec["pilot"]:
        expected = 30 if spec["scenario"] == "N" else 23
        summary["pilot_gate"] = (
            "PASS"
            if summary["status"] == "COMPLETE"
            and summary["commits"] == expected
            and summary["sealed"] == 30
            and capture.lost == 0
            and (spec["scenario"] == "N" or summary["recovery_status"] == "OBSERVED")
            else "FAIL"
        )
    write_json(directory / "result.json", summary)
    config_path.unlink()  # Only this owned disposable configuration; logs remain private.


def campaign(args):
    from smart_city.experiments.records import write_json

    dataset = Path(args.dataset).resolve()
    dataset.mkdir(parents=True, exist_ok=True)
    ledger_path = dataset / "metadata.json"
    if ledger_path.exists():
        ledger = json.loads(ledger_path.read_text())
        assert ledger.get("active_source_sha256", ledger["source_sha256"]) == identity(), (
            "Acquisition source changed; reconcile before resuming"
        )
        for r in ledger["runs"]:
            if r["status"] == "RUNNING":
                result = dataset / r["run_id"] / "result.json"
                r.update(
                    json.loads(result.read_text())
                    if result.exists()
                    else {"status": "INCOMPLETE", "reason": "INTERRUPTED_ATTEMPT"}
                )
    else:
        packages = {
            n: importlib.metadata.version(n)
            for n in ("paho-mqtt", "jsonschema", "fastapi", "uvicorn", "pytest")
        }
        broker_version = subprocess.run(
            [args.mosquitto, "-h"], capture_output=True, text=True
        ).stdout.splitlines()[0]
        ledger = {
            "protocol": "DEC11-v1.0",
            "execution_baseline": BASELINE,
            "source_sha256": identity(),
            "local_git": "UNVERIFIED_OWNERSHIP",
            "created_utc": datetime.now(UTC).isoformat(),
            "platform": platform.platform(),
            "python": platform.python_version(),
            "cpu": cpu_model(),
            "logical_cores": os.cpu_count(),
            "ram_bytes": ram_bytes(),
            "power_load_notes": (
                "Existing host/power settings unchanged; background load uncontrolled, "
                "serial local acquisition"
            ),
            "packages": packages,
            "mosquitto": broker_version,
            "clock": vars(time.get_clock_info("monotonic")),
            "config": {
                "delta": 1,
                "window": 0.8,
                "slots": 33,
                "scored": [3, 32],
                "poll_seconds": 0.02,
                "query_deadline": 0.25,
                "watchdog_interval": 0.25,
                "heartbeat_timeout": 1,
                "event_cap": 8192,
                "http_cap": 4096,
                "policy": "demo-threshold-v1",
                "sensors": ["traffic", "air_quality", "noise"],
                "mqtt": "3.1.1; QoS 1; retain false; loopback",
                "asgi_workers": 1,
                "queues": {
                    "readings": 256,
                    "health": 32,
                    "owner_controls": 32,
                    "owner_queries": 32,
                    "offers": 64,
                    "publisher": 64,
                    "subscriber_data": 64,
                    "subscriber_control": 8,
                    "bridge_data": 64,
                    "bridge_control": 8,
                },
            },
            "runs": [dict(s, status="PLANNED") for s in schedule()],
        }
        write_json(ledger_path, ledger)
        archive = dataset / "acquisition_source.zip"
        paths = sorted(ROOT.glob("src/**/*.py")) + [
            Path(__file__),
            ROOT / "docs/experiments/phase_09_experimental_plan.md",
            ROOT / "requirements-runtime.lock",
            ROOT / "requirements-dev.lock",
            ROOT / "pyproject.toml",
            ROOT / "README.md",
            ROOT / "docs/protocols/sensor_reading.schema.json",
            ROOT / "infrastructure/mosquitto.conf",
        ]
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as output:
            for path in paths:
                output.write(path, path.relative_to(ROOT).as_posix())
        ledger["source_archive_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
        write_json(ledger_path, ledger)
    if args.phase == "main":
        assert all(
            r.get("pilot_review", r.get("pilot_gate")) == "PASS"
            for r in ledger["runs"]
            if r["pilot"]
        ), "Both pilots require review/pass before main acquisition"
    for spec in ledger["runs"]:
        if spec["pilot"] != (args.phase == "pilots") or spec["status"] != "PLANNED":
            continue
        assert identity() == ledger.get("active_source_sha256", ledger["source_sha256"])
        directory = dataset / spec["run_id"]
        directory.mkdir()  # Never reuse an attempted run's raw directory.
        spec.update(status="RUNNING", started_utc=datetime.now(UTC).isoformat())
        write_json(ledger_path, ledger)
        private = ROOT / "evidence/local/phase09"
        private.mkdir(parents=True, exist_ok=True)
        with (private / (spec["run_id"] + "-process.log")).open("x") as log:
            command = [
                sys.executable,
                str(Path(__file__).resolve()),
                "--child",
                spec["run_id"],
                "--dataset",
                str(dataset),
                "--mosquitto",
                args.mosquitto,
            ]
            process = subprocess.Popen(
                command,
                stdout=log,
                stderr=log,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
                start_new_session=sys.platform != "win32",
            )
            try:
                code = process.wait(timeout=60)
                result = directory / "result.json"
                spec.update(
                    json.loads(result.read_text())
                    if result.exists()
                    else {
                        "status": "FAILURE",
                        "reason": "CHILD_EXIT_WITHOUT_RESULTS",
                        "exit_code": code,
                    }
                )
            except subprocess.TimeoutExpired:
                if sys.platform == "win32":
                    subprocess.run(
                        ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                        stdout=log,
                        stderr=log,
                        check=True,
                    )
                else:
                    import signal

                    os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=5)
                spec.update(status="FAILURE", reason="RUN_DEADLINE")
        spec["finished_utc"] = datetime.now(UTC).isoformat()
        write_json(ledger_path, ledger)
        print(
            json.dumps(
                {
                    "run": spec["run_id"],
                    "status": spec["status"],
                    "commits": spec.get("commits"),
                    "pilot_gate": spec.get("pilot_gate"),
                }
            ),
            flush=True,
        )
        time.sleep(2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="experiments/results/phase09_v1")
    parser.add_argument("--phase", choices=("pilots", "main"), default="pilots")
    parser.add_argument("--child")
    parser.add_argument("--mosquitto", default=os.environ.get("MOSQUITTO_BIN", "mosquitto"))
    args = parser.parse_args()
    if args.child:
        ledger = json.loads((Path(args.dataset) / "metadata.json").read_text())
        spec = next(r for r in ledger["runs"] if r["run_id"] == args.child)
        assert identity() == ledger.get("active_source_sha256", ledger["source_sha256"])
        asyncio.run(trial(spec, Path(args.dataset) / args.child, args.mosquitto))
    else:
        campaign(args)


if __name__ == "__main__":
    main()
