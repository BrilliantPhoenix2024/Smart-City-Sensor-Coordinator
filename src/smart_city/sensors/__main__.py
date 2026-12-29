"""Run finite local synthetic MQTT scenarios; no coordinator or REST application."""

import argparse
import asyncio
import json
import sys
from contextlib import ExitStack
from dataclasses import asdict
from uuid import uuid4

from .mqtt import Publisher
from .simulation import GENERATORS, Scenario, Session, simulate


async def run(session, scenario, publishers):
    origin = asyncio.get_running_loop().time() + session.delta
    async with asyncio.TaskGroup() as group:
        tasks = [
            group.create_task(
                simulate(
                    sensor,
                    session,
                    scenario,
                    lambda reading, p=publisher: asyncio.to_thread(p.publish, reading),
                    origin,
                )
            )
            for sensor, publisher in publishers.items()
        ]
    return [event for task in tasks for event in task.result()]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--epoch", default=None, help="Shared 32-hex session; generated if omitted")
    parser.add_argument("--slots", type=int, default=4)
    parser.add_argument("--delta", type=float, default=1)
    parser.add_argument("--window", type=float, default=0.8)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--scenario", choices=["normal", "silence", "delay"], default="normal")
    parser.add_argument("--silent", action="append", default=[], metavar="SENSOR:SLOT")
    parser.add_argument("--delay", action="append", default=[], metavar="SENSOR:SLOT:SECONDS")
    args = parser.parse_args(argv)
    try:
        session = Session(args.epoch or uuid4().hex, args.slots, args.delta, args.window, args.seed)
        preset = Scenario.preset(args.scenario)
        silent = frozenset((s, int(k)) for s, k in (x.split(":") for x in args.silent))
        delays = tuple((s, int(k), float(d)) for s, k, d in (x.split(":") for x in args.delay))
        scenario = Scenario(preset.silent | silent, preset.delays + delays)
        with ExitStack() as stack:
            publishers = {s: stack.enter_context(Publisher(s, args.port)) for s in GENERATORS}
            events = asyncio.run(run(session, scenario, publishers))
        for event in events:
            print(json.dumps({**event, "reading": asdict(event["reading"])}))
        return 0
    except KeyboardInterrupt:
        return 130
    except (ValueError, OSError, RuntimeError, ExceptionGroup) as error:
        print(f"Sensor run failed: {type(error).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
