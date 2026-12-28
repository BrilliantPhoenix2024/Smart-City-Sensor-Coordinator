# Evidence index and retention proposal

Evidence is scoped to the current uncommitted Phase 00 candidate on the approved
baseline. No accepted phase commit exists. See the phase report for results.

| Evidence ID | Location | Purpose |
|---|---|---|
| EV00-AUTH | docs/progress/phase_00_authorization.md | Faithful user-authorization record |
| EV00-BASE | evidence/phase00/baseline.json | Pre-edit baseline observations, remote connector provenance and source hashes |
| EV00-DEPS | evidence/phase00/dependency_sources.json; requirements-dev.lock | Exact tools, transitive versions, metadata and wheel hashes |
| EV00-INSTALL | evidence/phase00/01-lock-generation.json through numbered installation records | Actual setup commands/output/exit status, including qualifications |
| EV00-CHECKS | evidence/phase00/checks-final/ | Main venv tests, lint, formatting, dependency/text/Git checks and environment |
| EV00-REPRO | evidence/phase00/reproduction/ plus numbered reproduction installation records | Second clean same-host environment; not another machine/platform |
| EV00-CI | evidence/phase00/actionlint-tool.json; evidence/phase00/ci-static-validation.json | Validator provenance/checksum and static workflow result |
| EV00-REVIEW | evidence/phase00/final_git.json; evidence/phase00/file_manifest.json | Final Git/index review, exact file inventory and actual byte hashes |
| EV00-REPORT | reports/phases/phase_00_report.md | Mandatory A-I report and acceptance matrix |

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
