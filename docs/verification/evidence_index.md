# Evidence index and retention proposal

## Active Lean v2.0 evidence scope

Phase 00 is ACCEPTED at `c410191bab0a4e93269bb77729699e08e562598d`; all six
criteria, including AC00-04, were accepted by the user after
[successful hosted push run 52318121240](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52318121240).
Both operating-system jobs passed the clean-export and ordinary 11-test suites
and all required quality/privacy/integrity steps. This is the completed baseline,
not an instruction to rerun its historical audits.

The existing candidate/redaction manifests and original receipts are immutable
historical snapshots of that revision, not inventories of later mutable source.
Their checksum verification remains reproducible against that pinned Git snapshot
using the retained verifier. Do not refresh old digests to describe future changes.
Current working and actual staged bytes use privacy plus structured validation:
`python scripts/evidence_privacy.py --validate-formats` and, when staging is
authorized, the same command with `--staged`. See the
[publication policy](evidence_publication_policy.md) for the approved transition.

Future evidence is one concise phase report, actual test results, relevant raw
scientific data/trace links and direct CI/commit links. Sensitive originals remain
private. No new per-command derivative ledger or whole-source checksum manifest
is required by default. Dependency locks, justified immutable-evidence hashes and
scientific dataset/release integrity remain required where relevant.

All entries below are retained historical descriptions. Their former "current"
scopes, pending statuses, A-I formats and refresh rules apply to those checkpoints;
they do not override the active policy above. No prior failure or original hash
claim is rewritten by this migration.

## Process-local pytest temporary-root remediation — 2026-12-28

The latest authorization permits bounded temp diagnostics and retries, preserving
both earlier failures. Current records live in `evidence/public/temp-remediation/`:
`preservation.json` identifies the retained starting state; `diagnosis.json` and
`diagnostic-command.json` record default-root access and a new writable probe;
`clean-export.*` records the new isolated export, root preconditions and actual
full-suite outcomes; `checks/` records the ordinary complete quality suite.
Additional lock, static workflow and scope records describe current gates only.
See [current A-I checkpoint](../../reports/phases/phase_00_temp_remediation.md).
Previous `clean-checkout-fix/` records and blocker report retain their failed meaning.
Current public manifests are refreshed prospectively only after gates, never by
rewriting an original historical checksum claim. Final corrective SHA/hosted results
will be reported after execution outside the committed pre-hosted checkpoint.

## Clean-checkout corrective evidence — 2026-12-28

The initial committed revision `d21d3a9c1b2f5e46489b4640e8d299e20994a55d`
failed [push run 52313917270](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52313917270).
The later authorized correction is prospective; no historical outcome is rewritten.

| Evidence ID | Location | Meaning |
|---|---|---|
| EV00-CLEAN-HISTORY | evidence/public/clean-checkout-fix/history.json | Exact initial commit/run, fixture-setup classification and root cause |
| EV00-CLEAN-REGRESSION | evidence/public/clean-checkout-fix/clean-export.json and associated records | Target/cache absence, byte-identical fresh export, full pytest command/counts/XML |
| EV00-CLEAN-GATES | evidence/public/clean-checkout-fix/checks/ and other command records | Complete local quality checks; separate staged-byte gate required |
| EV00-CLEAN-REPORT | reports/phases/phase_00_clean_checkout_fix.md | Authorized correction and precommit verification checkpoint |

The current candidate/redaction manifests cover these new public records. Exact
private originals, mappings, isolated export and old committed manifests remain
outside public Git. The final corrective SHA and actual hosted outcome are
reported after execution, without silently editing the committed checkpoint.

The first cache-free regression returned exit 1 (8 passed, 3 setup errors) due
to local OS-temp `PermissionError`/WinError 5, despite verified `.cache` absence.
Execution stopped before later gates. The `checks/` records above are planned and
were not generated; no corrective commit/new hosted run exists. Existing manifests
remain the previous committed inventory and do not verify this uncommitted draft.

## Approved public publication layer — 2026-12-28

The user approved **Private Original Evidence + Sanitized Public Evidence** for all
phases. Follow `evidence_publication_policy.md`. Original raw bytes and manifests
are now held in restricted private custody outside Git; their public counterparts
are explicitly classified derivatives, not unchanged originals. Earlier claims
about raw records being present at public relative paths describe the historical
candidate and must be read with this dated publication revision.

| Current publication evidence | Purpose |
|---|---|
| evidence/public/private_archive_receipt.json | Non-sensitive custody/completeness/access-control/hash verification receipt |
| evidence/public/redaction_manifest.json | Original identifiers/hashes, public derivative hashes, categories and meaning assessment; no sensitive mappings |
| evidence/public/candidate_manifest.json | Sole current public candidate byte inventory; self excluded, redaction manifest included |
| evidence/public/verification/ | New privacy-safe local regression and publication evidence |
| reports/phases/phase_00_privacy_remediation.md | Findings, authorized actions, checks, limitations and gate conclusion |
| evidence/public/format_remediation.json | Original/previous/corrected digests, XML semantic round trips and reversible sanitized-text representations; superseded bytes privately preserved |
| evidence/public/verification-format/ | Actual regression and quality checks after the user's format-aware remediation authorization |
| reports/phases/phase_00_format_remediation.md | XML defect root cause, corrective scope, lossless whitespace, checks and pre-commit limitations |

Historical `file_manifest.json`, inventory and hash receipts refer to private
original bytes; their publication metadata states that scope. They must not be
used to verify the sanitized current files. Public placeholder bindings preserve
the target-absence/creation relationship, while exact private paths remain in
custody only. No scientific requirement, outcome, failure or approval is invented.

Evidence is scoped to the current uncommitted Phase 00 candidate on the approved
baseline. No accepted phase commit exists. Updated 2026-12-27 for the explicitly
authorized C00-01/C00-02 corrections; the prior index is archived byte-for-byte
under `evidence/phase00/corrections/history/project/`. Phase 00 remains REVIEW
PENDING. See the current phase and corrective-action reports for results.

| Evidence ID | Location | Purpose |
|---|---|---|
| EV00-AUTH | docs/progress/phase_00_authorization.md | Faithful user-authorization record |
| EV00-BASE | evidence/phase00/baseline.json | Original pre-edit record, unchanged; its historical event-scope label is superseded by the dated C00-01 erratum below |
| EV00-DEPS | evidence/phase00/dependency_sources.json; requirements-dev.lock | Exact tools, transitive versions, metadata and wheel hashes |
| EV00-INSTALL | evidence/phase00/01-lock-generation.json through numbered installation records | Actual setup commands/output/exit status, including qualifications |
| EV00-CHECKS | evidence/phase00/checks-final/ | Main venv tests, lint, formatting, dependency/text/Git checks and environment |
| EV00-REPRO | evidence/phase00/reproduction/ plus numbered reproduction installation records | Second clean same-host environment; not another machine/platform |
| EV00-CI | evidence/phase00/actionlint-tool.json; evidence/phase00/ci-static-validation.json | Validator provenance/checksum and static workflow result |
| EV00-REVIEW | evidence/phase00/final_git.json; evidence/phase00/file_manifest.json | Historical pre-correction candidate snapshot; retained, not a current-candidate manifest |
| EV00-REPORT | reports/phases/phase_00_report.md | Mandatory A-I report and acceptance matrix |
| EV00-CORR-AUTH | docs/progress/phase_00_corrections_authorization.md | Exact authorized correction scope and mandatory stopping condition |
| EV00-CORR-HISTORY | evidence/phase00/corrections/history/archive_receipt.json | Byte-preserved report/index/environment/tracker versions and independent-audit artifacts with source hashes |
| EV00-CORR-ERRATUM | docs/verification/phase_00_ci_query_erratum.md | Dated correction of unsupported historical push-event attribution; original record remains unchanged |
| EV00-CORR-PUSH | evidence/phase00/corrections/push_query.json | New read-only explicit event=push request, UTC timestamps, complete response/error state and limits; empty is not CI success |
| EV00-CORR-FRESH | evidence/phase00/corrections/fresh-environment/ | Unique target plan, pre-creation absence/OS/Python command, creation, isolation, wheel hashes, sequential hash-enforced installs and full checks |
| EV00-CORR-REGRESSION | evidence/phase00/corrections/regression/ | Post-correction Phase 00 regression, static CI and scope/requirements checks |
| EV00-CORR-REVIEW | evidence/phase00/corrections/final_git.json; evidence/phase00/corrections/file_manifest.json | Corrective candidate's current Git inventory and bytes, separate from historical snapshots |
| EV00-CORR-REPORT | reports/phases/phase_00_corrective_actions.md | Findings/root causes, authorized actions, files/commands, before-after acceptance and recommendation |

## Historical interpretation and current closure

The original connector request omitted `event`; omission at a connector does not
establish that the underlying API query was unfiltered, and does not establish an
explicit push filter. Read EV00-BASE with EV00-CORR-ERRATUM. The new push query is
new evidence and must not be retroactively substituted for the old request.
Earlier failed attempts, audit findings and original approvals remain history.

The original two environments and their setup logs are retained. The third venv
has a UUID-based path and a recorded nonexistence precondition; this establishes
fresh creation for the new run without inventing retrospective evidence for the
old runs. All environments use the same host, so no cross-platform inference is
permitted. AC00-04 remains PARTIAL until actual successful hosted candidate CI
is independently verified. An approval recommendation is not user approval.

## Proposed retention and integrity policy

Retain small text records, source/configuration, tool-source metadata, commands,
exit codes, failed attempts, raw scientific results and analysis scripts under
version control after separate approval to commit. Do not retain secrets,
environment-variable dumps, account payloads, venvs, caches or uncontrolled large
artifacts. `.cache/lock-wheels` and validator binaries are ignored and disposable.
`evidence/local/` is for repeat runs, not silent replacement of reviewed records.
Large datasets/release assets require an explicit retention/distribution decision
before collection or publication. This proposal awaits Phase 00 review (DEC-15).

Each verification run uses a new directory and records command array, cwd, UTC
timestamp, monotonic duration, stdout/stderr and exit code. Generated pytest XML
may use platform-native line endings and is treated as raw tool evidence, not
hand-normalized result content. Preserve failures and annotate corrections.
Checksums identify actual bytes, not correctness or user approval. The final file
manifest excludes itself to avoid self-reference, ignored caches and virtual
environments. It identifies copied governance source bytes and the uncommitted
candidate; a later commit requires a fresh approved index/worktree check.

Claims must use VERIFIED (with environment/evidence), PARTIAL, NOT VERIFIED,
FAILED, PLANNED, NOT APPLICABLE or BLOCKED. Formal verification, experiments,
coverage and hosted CI must never be inferred from scaffold smoke checks.
