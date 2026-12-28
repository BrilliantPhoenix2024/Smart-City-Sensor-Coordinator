"""Record an infrastructure command without shell interpolation or hidden exit codes."""

import argparse
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from evidence_privacy import public_record, sanitize


def record(command, output, cwd=None, *, env=None):
    started = datetime.now(UTC).isoformat()
    start = perf_counter()
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
            check=False,
        )
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except (OSError, subprocess.TimeoutExpired) as error:
        code, stdout, stderr = 124, "", str(error)
    payload = {
        "command": command,
        "cwd": str(Path(cwd or Path.cwd()).resolve()),
        "started_utc": started,
        "duration_seconds": round(perf_counter() - start, 6),
        "exit_code": code,
        "stdout": stdout,
        "stderr": stderr,
    }
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    public_record(payload, output)
    print(sanitize(f"{output}: exit {code}")[0])
    print(sanitize(stdout)[0], end="")
    print(sanitize(stderr)[0], end="")
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("a command is required after --")
    raise SystemExit(record(command, args.output))
