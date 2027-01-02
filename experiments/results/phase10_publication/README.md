# Phase 10 dataset distribution and reproduction

Revised distribution authorized on 2027-01-02. Scientific results are conditionally
accepted; final Phase 10 acceptance still requires publication and Windows/Ubuntu CI.

All **183 original files (278,651,908 bytes)** remain unchanged in the ignored
`experiments/results/phase10_v1/` directory. They are not Git publication candidates.
The verified lossless archive is retained locally at
`release-staging/phase10/smart-city-phase10-v1-dataset.zip` (also ignored).
Its 183 members are rooted at `phase10_v1/`, with relative paths and no host metadata.

- Archive size: **4,656,880 bytes**.
- SHA-256: `30963971e75d86d0da496b965957e274d442680eb16288989d1a1e51d807abd9`.
- Source identity: `7b8dd1b866823a29d137eb30a206c6434cea8903c18d3e2bcd59647048a44143`.
- Accepted source baseline: `9a82d11c55081ab98aae6acdcf7de6c76fc4ff01`.
- CRC, exact/unique member coverage, fresh-directory disk restoration and byte-for-byte
  equality of all originals/restored files: **PASS**, packaging command exit 0.
- Archive verification timestamp: 2027-01-02T17:37:03.457927+00:00.

The [distribution record](distribution.json) contains every relative filename,
byte count and SHA-256, archive identity and verification method. This dataset
inventory is justified by the separately distributed immutable artifact; it is
not a replacement whole-repository evidence framework.

[Ledger](ledger.json), [summary](summary.json) and [comparisons](comparisons.csv)
are byte-identical copies of the original lightweight outputs. The
[synthetic control summary](synthetic_controls_summary.json) is explicitly a compact
derivative: it retains both outcomes/reference IDs/divergence paths and the source
file hash, omitting only the large copied projections. The complete original
`synthetic_controls.json` remains in the raw directory and archive.

## Release custody

**Phase 13 task:** publish this exact, reverified archive as a GitHub Release asset
only after explicit Phase 13 tag/release authorization. No release, tag or public
download URL exists for it yet. Preserve the originals, ZIP and this checksum
through subsequent phases; local retention is not independently hosted custody.
Phase 09 published data/history is unchanged. Before release, recheck SHA-256,
member coverage/privacy and the authorization; do not recreate or silently replace
the verified archive.

## Reproduce comparisons without acquiring experiments

Use the repository's existing isolated Python 3.13 environment and pinned dependencies.
Obtain the archive from its local custodian now, or the authorized Phase 13 asset
later, and place it at the ignored archive path above. From the repository root,
verify and extract into a **new** ignored replay directory:

```python
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

record = json.loads(Path("experiments/results/phase10_publication/distribution.json")
                    .read_text(encoding="utf-8"))
archive = Path(record["archive_local_relative_path"])
assert hashlib.sha256(archive.read_bytes()).hexdigest() == record["archive_sha256"]
target = Path("release-staging/phase10/replay-inputs")
assert not target.exists(), "Preserve an existing replay; choose another fresh target"
with ZipFile(archive) as bundle:
    expected = ["phase10_v1/" + row["path"] for row in record["files"]]
    assert bundle.namelist() == expected and len(set(expected)) == 183
    assert bundle.testzip() is None
    target.mkdir(parents=True)
    bundle.extractall(target)
for row in record["files"]:
    data = (target / "phase10_v1" / row["path"]).read_bytes()
    assert len(data) == row["bytes"]
    assert hashlib.sha256(data).hexdigest() == row["sha256"]
```

Then run only the pure comparator on that restored copy:

```text
python experiments/scripts/evaluate_determinism.py --phase compare --directory release-staging/phase10/replay-inputs/phase10_v1
```

Expected: 179 runs; 99 MATCH, seven CHANGED_INPUT, two UNKNOWN; no failed checks;
two detected synthetic controls. Compare the regenerated `comparisons.csv`,
`summary.json` and `synthetic_controls.json` hashes with their inventory entries.
This rewrites only derived outputs in the replay copy; it does not run actors,
MQTT/HTTP acquisition or any Phase 09/10 campaign. The approved normative spec is
recoverable as the exact bytes before `\n## 7.` in the specification; its hash and
the frozen case-plan hash are retained in the ledger/distribution record.

## Hosted verification scope

CI does not download the archive or execute the 179-run evaluation. The existing
unit, real Mosquitto/HTTP/resilience, clean-checkout, quality, hash-install and
privacy gates remain active. The Phase 10 tests execute independent fixtures and
projection controls without raw data. A focused publication-contract test verifies
the 183-entry inventory, source identity, hashes of retained outputs, 179-run
completion ledger, all 108 classifications and synthetic-control provenance.
Missing lightweight files or mismatched bytes fail; archive absence causes no skip.
Actual archive restoration is locally verified, not falsely attributed to hosted CI.
