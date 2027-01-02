# Phase 10 - Observational determinism evaluation

Status: **CONDITIONALLY ACCEPTED - PUBLICATION/CI PENDING** (2027-01-02).
The user accepted DEC-12 v1.0, DEL-06 and all six scientific criteria, subject to
revised distribution, publication and successful Windows/Ubuntu hosted CI. Accepted starting main revision:
`9a82d11c55081ab98aae6acdcf7de6c76fc4ff01` (independently reconfirmed through
GitHub branch API before execution). No application source or dependency changed.

## Acceptance results

The original [AC10-01-06 requirements](../../docs/acceptance_criteria.md) are unchanged.
PASS below is bounded empirical/inspection evidence, not mathematical proof.

| Criterion | Local result | Actual evidence and limits |
|---|---|---|
| AC10-01 | PASS | Approved I/P and guard-time/control assumptions in specification v1.0; frozen scripts, oracle and source identity; inspected against FSM/architecture. Abstract core readiness is separate from operational health. |
| AC10-02 | PASS | All TAN/TNA/ATN/ANT/NTA/NAT orders for NORMAL and ALERT, three seeds, eight slots per history; 30 corresponding comparisons MATCH. |
| AC10-03 | PASS | Repeated and fault histories, missing/continued/multiple-silence/recovery, duplicates/conflicts, exact cutoff/expiry, cancellation, stale controls and invalid input; seven negatives distinguish changed inputs. |
| AC10-04 | PASS | 179 preserved runs, complete ledger, raw inputs/events/barriers, independent conformance and 108 classifications; 175 saved projections reproduce exactly; all three comparison outputs byte-identical on replay. |
| AC10-05 | PASS | Zero actual counterexamples among 99 eligible pairs; all 175 controlled runs independently conform. Two live pairs honestly UNKNOWN; four live safety checks PASS but full health conformance UNKNOWN. No failed/unknown acquisition excluded or replaced. |
| AC10-06 | PASS | DEL-06/RQ3 reflection explains cross-run vs single-run claims, assumptions, controls and finite-evidence limits. No universal proof or exhaustive interleaving claim. |

## Scientific evidence

The [approved specification and DEL-06 reflection](../../docs/formal/observational_determinism_proposal.md)
contains the full definitions, observed findings and limitations. The
[frozen case plan](../../experiments/scenarios/phase10_cases.json),
[ledger](../../experiments/results/phase10_publication/ledger.json),
[comparison table](../../experiments/results/phase10_publication/comparisons.csv) and
[summary](../../experiments/results/phase10_publication/summary.json) retain the lightweight
publication evidence; all original traces are preserved in the separately distributed ZIP.

145 core histories + 30 actor histories + four real MQTT/HTTP runs completed.
99 controlled pairs MATCH; seven negative pairs CHANGED_INPUT with different P;
two live pairs UNKNOWN. Both synthetic comparator mutations detected. There are
zero COUNTEREXAMPLE, PREMISE_VIOLATION or failed acquisitions. Independent controlled
conformance is 175 PASS; four live runs retain UNKNOWN for full health conformance,
with visible safety/HTTP/cleanup checks PASS and zero capture loss.

Normal live runs committed 8/8; silence runs 6/8, T07 in slot 3, recovery only T15
in slot 4; 88 HTTP responses per run. Full health-input provenance was not captured,
so different live projections cannot establish a counterexample. Intended TAN
normal slot 0 was actually admitted N-T-A; raw order was preserved. No live retry.

Evaluation source identity:
`7b8dd1b866823a29d137eb30a206c6434cea8903c18d3e2bcd59647048a44143`.
Every run matches it. The frozen specification is preserved verbatim as the prefix
before `\n## 7.`; its SHA-256 matches the ledger's pre-execution specification hash.
183 dataset files occupy 278,651,908 bytes; largest 2,007,468 bytes. Raw and projected
barriers are deliberately retained for inspection; no per-file evidence framework.
All 98 Phase 09 run directories and accepted analyses remain untouched.

## Verification

Environment: Windows 10 build 19045, isolated CPython 3.13.16, Mosquitto 2.1.2.
Existing pinned/hash-locked dependencies were reused; no installation or lock change.

| Command/check | Actual result |
|---|---|
| `python -m pytest tests/unit/test_observational_determinism.py -q -o cache_dir=<new-private-root>/cache` | Final targeted: 33 passed, exit 0, 4.14 s. |
| `python -m pytest -q -o cache_dir=<new-private-root>/cache --junitxml <new-private-root>/pytest.xml` | One final full cycle: **290 passed, 0 failed, 0 skipped**, exit 0, 131.63 s; all 257 accepted regressions retained, including real broker/HTTP/resilience tests. |
| `python -m ruff check .` | All checks passed, exit 0. |
| `python -m ruff format --check .` | 109 files already formatted, exit 0. |
| `python -m pip check` | No broken requirements found, exit 0. |
| `.cache/tools/actionlint.exe .github/workflows/ci.yml` | No findings, exit 0. |
| Controlled and live acquisition CLI, separately | Each exit 0; exactly 175 controlled and four live IDs, no replacements. |
| Saved projection rebuild + `--phase compare` equivalent pure replay | Zero differences; three output files byte-identical; no experimental execution. |
| Working documentation, privacy/structured evidence and whitespace | Ignore-aware working inventory: 1,085 files; text/link errors 0, privacy/structured findings 0; all 191 scoped working files have no trailing whitespace, exit 0. Final edited documentation rechecked separately. This is not a staged-byte gate. |
| Native Git diff/status | `git status --short --branch`: exit 128 (ownership rejection). `git diff --check`: exit 129 (repository unavailable in this sandbox). NOT VERIFIED; no security bypass. Native owner verification required at publication gate. |

Private logs: `evidence/local/phase10/`; final full regression:
`final-08ef3ed0fef047f9ad34e6e0efbbbd80/pytest.txt` and `pytest.xml`.
The initial evaluator test attempt failed (29 failed, four passed) because its
oracle compared tuple readings with JSON list readings. Fixed only evaluator
representation before acquisition; initial output retained. The next 33-test pass
was followed by a strengthened readiness/rejection oracle and another necessary
33-test pass. A pre-execution fixture prose correction records that a missed-input
breach preserves abstract readiness; normative FSM behavior was not changed.
Neither fixture-development result is hidden or counted as an acquired run.
A documentation encoding round trip was corrected before handoff; the frozen
specification prefix was recovered byte-exact and checked against its original
pre-execution SHA-256. No acquired trace or projection was changed.

## Scope, Git and handoff

Changed for this phase: approved DEC-12 specification, decision register, rolling
tracker, case plan, one evaluator, focused tests, retained dataset and this report.
The pre-existing accepted Phase 09 closure report is preserved. No FSM, architecture,
API, actor source, dependency, Phase 09 raw data, analysis or CI workflow was edited.
Local Git ownership prevents an authoritative tracked/staged inventory; working-file
scope is inspected separately. No staging, commit, push or security change occurred.

Limits: finite seeds/horizons on one host, selected actor races and operation roles,
synthetic readings; live I-equivalence unknown. No universal correctness, exhaustive
model checking, cross-platform evaluation, real-city/scalability or exactly-once
transport conclusion. Hosted CI for this unpublished candidate is NOT VERIFIED.
The 2026-12-31 REVIEW PENDING gate is superseded by the scoped publication
authorization below. Do not acquire more runs or begin Phase 11.


## Revised dataset distribution and authorized publication - 2027-01-02

All scientific findings and the historical verification above are preserved. The
user prohibits committing the 278,651,908-byte raw dataset to Git. All 183 originals
remain byte-identical in `experiments/results/phase10_v1/`, now narrowly ignored.
`release-staging/phase10/` is also ignored; it retains the verified archive and
fresh-directory restoration. Nothing was deleted, moved or rewritten in raw data;
Phase 09 published files/history are untouched. No Git LFS/dependency/CI change.

Archive: `smart-city-phase10-v1-dataset.zip`, **4,656,880 bytes**, SHA-256
`30963971e75d86d0da496b965957e274d442680eb16288989d1a1e51d807abd9`.
CRC, exact 183-member coverage (no duplicates/unsafe paths), disk extraction,
byte-for-byte restoration, per-file SHA-256 and unchanged original bytes PASS;
packaging exit 0 at 2027-01-02T17:37:03.457927+00:00. Recorded source identity
remains `7b8dd1b866823a29d137eb30a206c6434cea8903c18d3e2bcd59647048a44143`.

The [distribution README](../../experiments/results/phase10_publication/README.md)
and [distribution record](../../experiments/results/phase10_publication/distribution.json)
provide reproduction instructions, full relative inventory/hashes and custody.
Repository copies of ledger/summary/comparisons are byte-identical. The compact
synthetic-control summary is labeled as a derivative; the complete original and
mutated projections remain in the ZIP. **Phase 13 task:** reverify and publish this
exact ZIP as a Release asset only with explicit Phase 13 authorization. No release,
tag, asset upload or public availability is claimed now. Preserve originals/ZIP.

Only packaging-affected checks are repeated. An ignore-aware fresh export contained
908 working candidate files and **no raw dataset or release-staging directory**.
The Phase 10 tests there passed: **34 passed, zero failed/skipped**, exit 0, 6.98 s.
This includes one new lightweight-publication contract test; the prior 33 evaluator
fixture tests execute normally without raw data. No campaign or live pair was rerun.
The existing complete **290-test** local result remains valid for unchanged
application/evaluator code; hosted clean/full suites now expect **291** tests due
solely to the added publication test, not a local full-suite rerun.
CI still runs real MQTT/HTTP/resilience, hash installation, source export and all
quality/privacy gates. It does not download the archive, run the 179-run campaign,
skip tests or pretend to verify unavailable raw bytes.

Private affected-check logs: `evidence/local/phase10/package-command.txt`,
`thin-export.json`, `packaging-pytest-25022795bb4e44a5aa8b7d141b471bca/pytest.txt`.
Working checks: 908 Git-eligible working files, zero documentation/link, privacy/
structured or scoped whitespace findings, exit 0. Comparison against the accepted
remote Git tree found exactly 15 intended files (11 new, four modified), no deletion
and no unrelated changes; raw/archive directories excluded. The index remains
unverified pending native owner execution. Packaging hash/coverage checks are
dataset integrity evidence, not independent scientific replication.

The new provenance test was refined to compare frozen snapshot identities rather
than incorrectly requiring future application revisions to retain an old source
hash. Only that affected test was rerun on the data-free export: one passed,
33 deselected, zero skips/failures, exit 0, 0.76 s. The previous 33 tests remain
valid. Ruff lint/format PASS after the final formatting correction; final edited
text/test scoped privacy/documentation/whitespace recheck PASS.
Private final contract log: packaging-contract-5ba38512cf654420aebc8432b47b20e2/pytest.txt.

Remote main was reconfirmed at the accepted starting SHA through GitHub on
2027-01-02. Sandbox `git status --short --branch` still fails with ownership exit
128. No bypass/security change is permitted. Native owner PowerShell must verify
branch/HEAD/remote, intended diff, exclusion and exact index bytes before commit.
Commit/push to origin/main are explicitly authorized with message
`test(determinism): evaluate order-independent synchronous-reactive behaviour`.
The native handoff stops unless actual staged gates pass, then performs the authorized
commit/push and reports exact SHAs. Wait for its actual output; no commit/push/hosted
result is claimed from the sandbox.
Phase 10 becomes **ACCEPTED only after all publication and actual hosted gates pass**.
Stop before Phase 11; no standalone checkpoint commit.


### Exact native publication scope

The 15-file scope includes `.gitignore`, `docs/decisions/README.md`,
`docs/progress/phase_status.md`, `docs/formal/observational_determinism_proposal.md`,
`reports/phases/phase_09_report.md` (pre-existing accepted closure only),
`reports/phases/phase_10_report.md`, `experiments/scenarios/phase10_cases.json`,
`experiments/scripts/evaluate_determinism.py`,
`tests/unit/test_observational_determinism.py`, and exactly six files under
`experiments/results/phase10_publication/`: `README.md`, `distribution.json`,
`ledger.json`, `summary.json`, `comparisons.csv`, `synthetic_controls_summary.json`.
The private handoff `evidence/local/phase10/publish_phase10.ps1` is excluded from
Git and contains only this authorized one-off native workflow. It stops on baseline,
existing-index, scope, exclusion, privacy, whitespace, commit or push failure.
No security setting is changed and no archive is uploaded by that workflow.
Native results and exact-SHA hosted CI must be observed before final acceptance.

Native handoff outcome: the user reported PSSecurityException because Windows
PowerShell script execution is disabled. The `.ps1` was not loaded and executed no
Git commands. Keep it as unexecuted local history; do not change Execution Policy
or use alternate script-loading/bypass techniques. Continue through direct native
interactive Git commands, beginning with baseline/status/index reconciliation,
then the same 15-file staged gates and already-authorized commit/push. No new
scientific/packaging verification is invalidated by this launch failure.

Native baseline reconciliation subsequently PASS (user-supplied command output):
branch `main`; local HEAD and remote main both match the approved starting SHA;
index is empty; raw dataset/release-staging have no tracked files. Status matches
the intended publication scope. Proceed to direct native staged-byte gates under
the existing authorization; commit, push and exact-SHA hosted CI remain pending.


## Published revision and first hosted CI finding - 2027-01-02

Native staged gates passed for exactly 15 files (908 index files, no privacy/
structured findings, documentation/link errors zero, whitespace exit 0). The user
committed/pushed `b506046f8c0bc1d739fdf392bd5b0042d6b217ec`; native HEAD and remote
SHA matched and native status was clean. GitHub independently confirmed remote
main and a one-commit comparison against the approved baseline: 11 added/four
modified, no deletions, raw dataset/archive excluded. No security bypass occurred.

Exact-SHA push [run 53336464850](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/53336464850)
found a documentation-only formatting defect. Ubuntu job 165178743681 completed
clean-checkout **291 passed, zero failures/errors/skips, 85.36 s**, and ordinary
regression **291 passed, zero failures/errors/skips, 89.77 s**. Ruff lint, pip check,
repository links/text and Git whitespace passed. Ruff formatting failed only on
the Python reproduction block in the new dataset-publication README; therefore
that job FAILED and the final privacy step was skipped, not verified. Windows
job 165178744059 also completed: clean-checkout **291 passed, zero failures/errors/
skips, 126.16 s**, ordinary **291 passed, zero failures/errors/skips, 125.79 s**;
the same sole README-formatting failure occurred. Other quality checks passed;
final privacy was skipped. Both job failures and complete original logs are retained.

Root cause: packaging verification checked the edited Python test's format but
omitted the newly added Markdown code block from its affected-file formatting
scope. Correction: apply Ruff's formatter to that block only. The original commit
and failed hosted run remain preserved. No application/evaluator code, scientific
result, source identity, original dataset, ZIP or checksum changed. Local Ruff
0.17.8 now reports **111 files already formatted**, exit 0, and lint PASS.
Only related documentation/privacy/whitespace checks are repeated; full local
regression/acquisition is not repeated for this formatting correction. Publish a
narrow follow-up commit under the existing authorization, preserving history,
then require both full hosted jobs and privacy gates for the new exact SHA.
Phase 10 remains CONDITIONALLY ACCEPTED - PUBLICATION/CI PENDING.
