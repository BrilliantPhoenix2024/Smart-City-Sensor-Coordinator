"""Download the pinned upstream Windows actionlint validator into an ignored cache."""

import hashlib
import io
import json
import urllib.request
import zipfile
from datetime import UTC, datetime
from pathlib import Path

VERSION = "1.7.12"
ROOT = Path(__file__).resolve().parents[1]


def main():
    asset = f"actionlint_{VERSION}_windows_amd64.zip"
    base = f"https://github.com/rhysd/actionlint/releases/download/v{VERSION}"
    checksum_url = f"{base}/actionlint_{VERSION}_checksums.txt"
    with urllib.request.urlopen(checksum_url, timeout=60) as response:
        checksums = response.read().decode("utf-8")
    expected = next(line.split()[0] for line in checksums.splitlines() if line.endswith(asset))
    with urllib.request.urlopen(f"{base}/{asset}", timeout=60) as response:
        archive_bytes = response.read()
    observed = hashlib.sha256(archive_bytes).hexdigest()
    if observed != expected:
        raise SystemExit("Upstream archive checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        executable = archive.read("actionlint.exe")
    target = ROOT / ".cache" / "tools" / "actionlint.exe"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(executable)
    evidence = {
        "version": VERSION,
        "retrieved_utc": datetime.now(UTC).isoformat(),
        "asset_url": f"{base}/{asset}",
        "checksum_url": checksum_url,
        "archive_sha256": observed,
        "checksum_matches_upstream": True,
        "executable_sha256": hashlib.sha256(executable).hexdigest(),
    }
    (ROOT / "evidence/phase00/actionlint-tool.json").write_text(
        json.dumps(evidence, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Verified upstream archive checksum; wrote {target}")


if __name__ == "__main__":
    main()
