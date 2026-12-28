# Evidence publication policy — Lean v2.0

The user approved this prospective migration after accepting Phase 00 at
`c410191bab0a4e93269bb77729699e08e562598d`. It changes routine evidence handling,
not scientific acceptance, privacy safeguards or authorization boundaries.
Earlier versions remain in Git. Historical records and private originals are
preserved; this policy does not reopen the accepted phase.

## Private originals and truthful public evidence

Never commit secrets, personal paths, private raw logs, environment directories,
caches or private custody locations/mappings. Retain sensitive originals outside
public Git under the existing access restrictions; do not delete, silently
rewrite or upload them. Local custody is not third-party certification.

Publish concise privacy-safe results and direct CI/commit links. Routine verification
does not require a separate original/derivative pair for every command or bulk
transcripts in Git. Existing recorder/sanitizer helpers may be reused when useful;
do not build another pipeline. If they use temporary private custody, preserve any
necessary scientific originals durably before claiming durable evidence closure.

Preserve actual outcomes, timestamps, counts, units, relationships and qualifications.
Sanitization must not turn a failure into success or hide missing data. Symbolic
paths are not executable private bindings. Never publish reversible encodings of
private raw values. Preserve raw scientific measurements and reproduction scripts;
protect or explicitly correct any evidence used to support a scientific claim.

## Historical manifests: explicit snapshot transition

The existing `evidence/public/candidate_manifest.json`,
`evidence/public/redaction_manifest.json`, original receipts and earlier manifests
remain byte-identical historical records. Their recorded scopes and digests belong
to the accepted Git snapshot `c410191bab0a4e93269bb77729699e08e562598d` or their
explicitly earlier revisions. A historical reference to the "current candidate"
means that checkpoint, not later mutable source or documentation.

Do not refresh those original digests for routine future changes or present new
values as historical measurements. Legacy verification remains available through
`python scripts/evidence_privacy.py --verify-manifests`, using the corresponding
pinned snapshot's file inventory/bytes. The accepted snapshot passed this check
in both hosted jobs. The retained `verify` implementation is unchanged. Running
that historical-inventory check on later modified source is a scope mismatch,
not evidence that the historical snapshot passed for the new source.

Routine source/document integrity uses Git history, reviewed diffs and actual
staged bytes. There is no new per-file checksum/derivative manifest by default.
Hashes remain required where justified: dependency locks, immutable evidence,
experimental datasets and distributed/release artifacts. Existing historical
claims remain verifiable; modifying evidence requires explicit provenance, not
silent replacement. Private original custody is not relaxed by this transition.

## Active working and staged gates

```powershell
python scripts/evidence_privacy.py --validate-formats
python scripts/evidence_privacy.py --staged --validate-formats
```

The first screens every Git-eligible working file, including new files, and checks
structured evidence using the existing XML/JSON/lossless-carrier validators. The
second inspects actual index blobs when staging is authorized. No blanket evidence
exemptions or ignored findings. Reject private paths, credential shapes, unnecessary
host identifiers and excluded runtime artifacts. Review content contextually;
pattern screening cannot prove the absence of every secret or privacy issue.

This explicit mode replaces the routine whole-source manifest gate under the
approved migration. The workflow command changes with this policy. Privacy and
structured validation remain mandatory; dependency hashes, meaningful tests,
Ruff, documentation/local links, whitespace and required hosted CI remain active.
Do not label this mode as verification of a new source checksum inventory.

Preserve existing XML semantics and namespaces, reject unsafe declarations and
retain meaningful whitespace through the existing format-aware serializer/carrier.
Do not discard diagnostic content or silently change historical counts. Validate
new scientific data formats with appropriate tools in their applicable phases.
Unsupported binary material or privacy uncertainty needs contextual review.

## Scope and approval

Use one concise phase report with actual results, failures/skips, limitations and
relevant experiment/trace/CI links. Do not expand an administrative evidence ledger
for every edit. Preserve all prior reports and archive history.

Fix ordinary technical defects in the authorized scope with bounded retries.
Stop for a genuine privacy/security issue, unresolved scientific requirement,
material scope change or inability to meet a mandatory criterion safely. This
policy does not authorize Git publication, new phases, scientific model changes,
release/tag creation or repository visibility changes.
