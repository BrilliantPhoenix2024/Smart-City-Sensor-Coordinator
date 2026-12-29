"""Single-worker loopback demonstration. Start the private broker separately."""

import argparse

import uvicorn

from smart_city.sensors.simulation import Scenario

from .app import create_app
from .runtime import Config


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--broker-port", type=int, default=1883)
    parser.add_argument("--http-port", type=int, default=8000)
    parser.add_argument("--slots", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--scenario", choices=("normal", "silence", "delay"), default="normal")
    args = parser.parse_args(argv)
    if not 1 <= args.http_port <= 65535:
        parser.error("HTTP port must be in 1..65535")
    try:
        config = Config(
            broker_port=args.broker_port,
            slots=args.slots,
            seed=args.seed,
            scenario=Scenario.preset(args.scenario),
        )
    except ValueError as error:
        parser.error(str(error))
    uvicorn.run(
        create_app(config),
        host="127.0.0.1",
        port=args.http_port,
        workers=1,
        loop="asyncio",
        http="h11",
        ws="none",
        lifespan="on",
        proxy_headers=False,
        timeout_graceful_shutdown=2,
        access_log=False,
    )


if __name__ == "__main__":
    main()
