# Phase 00 — Authorized Format-Aware Evidence Remediation

## A. Authorization and preserved starting state

Date: 2026-12-28 (Asia/Tehran). The user explicitly authorized XML-aware
sanitization, meaningful-whitespace carriers, focused regression tests and
necessary provenance/manifest updates, followed by the previously conditional
commit/push/hosted-CI sequence only after all gates pass. Final Phase 00 approval
remains with the user; no Phase 01 or scientific decision is authorized.

Preflight reconfirmed main, origin and approved HEAD
`ba5c296396b0acf82217fe6dfc6d599972d87469`, and preserved all 246 staged byte hashes,
the 92 whitespace diagnostics, exact failed command/exit 2 and previous manifests.
All 218 private originals verified unchanged. Superseded public derivatives are
preserved privately before replacement. Private locations/mappings are not published.

## B. Root cause and corrected processing

The earlier implementation substituted path placeholders into serialized XML
without XML-aware escaping. This made a historical public pytest error document
malformed, although its private original was well-formed. Earlier byte/privacy
checks did not establish XML validity. An attempted blind whitespace removal would
also have changed diagnostic character data; it was stopped without application.
The previous failures and stop reports remain evidence, not silently corrected
historical outcomes.

`scripts/evidence_privacy.py` now parses bounded UTF-8 XML using the standard-library
DOM before transforming attribute/text values. It preserves namespace/prefix,
ordered attributes, hierarchy, comments/processing instructions and logical
character data. Serialization escapes markup once; line-end spaces/tabs and
explicit carriage returns use numeric references. Reparse must reproduce the
transformed logical signature. Repeated sanitization is deterministic/idempotent.
CDATA lexical form may become escaped text with identical logical character data.
DTD/entity declarations are rejected before parsing; no external entity is resolved.
Oversized/deep/unsupported content is rejected rather than silently discarded.

All 10 existing public XML files were regenerated from verified private originals,
not repaired by blindly editing the malformed public bytes. Four `.md.txt`
historical snapshots now use a labeled JSON string carrier. Decoding `content`
exactly restores the previous sanitized logical snapshot, including Markdown hard
breaks, code indentation, command output and meaningful EOF whitespace. Private
raw text is not encoded for publication; the carrier rejects private content.
Only the active acceptance document's extra final blank line was removed as
cosmetic; every canonical acceptance line is unchanged.

## C. Changed files and narrow scope

- `scripts/evidence_privacy.py`: XML-aware transformation/serialization, lossless
  text carrier and format-appropriate public/staged validation.
- `tests/unit/test_format_aware_evidence.py`: seven synthetic focused regressions.
- Ten XML derivatives and associated publication receipts, four text snapshot
  carriers and the active acceptance document's EOF representation.
- `evidence/public/format_remediation.json`, affected public redaction/candidate
  hashes, new verification records and necessary policy/index documentation.
- This pre-commit report. Original raw/private evidence and earlier original
  digest claims remain unchanged; previous derivative digests are retained.

No repository-wide formatting or whitespace-rule/configuration exemption was
introduced. No dependency/version/lock, actor/application logic, research question,
scope or unresolved FSM semantics changed. The actual restaged path count must be
measured, not assumed equal to 246.

## D. Semantic and integrity evidence

`evidence/public/format_remediation.json` maps original identifiers/digests to
previous and corrected public hashes, per-format transformations and round-trip
results. Updated receipts retain previous digests and label the new serialization.
The redaction manifest identifies superseded derivatives; only the canonical
public candidate manifest verifies current bytes. Self-reference exclusions remain
explicit and do not conceal private or runtime artifacts.

XML logical signatures verify ordered namespace/attribute structure and exact
transformed character data. Text-carrier decoding is exact for already-sanitized
logical text, so significant whitespace is not deleted. Synthetic tests cover
element/attribute paths, angle brackets/ampersands/both quote kinds, namespaces,
comments/PI/order, CDATA logical text, explicit CR/LF/tab references, no double
escaping, idempotence, immutable input, result fields, DTD/entity rejection and
private-content refusal. Tests use synthetic inputs, not private archive fixtures.

## E. Verification and gate sequence

The focused development suite recorded six passing format tests. The complete
current suite is the prior four infrastructure tests plus those six regressions;
actual final counts/commands/exit codes are recorded under
`evidence/public/verification-format/`. These are packaging/evidence tests only,
not FSM/MQTT/SR/API scientific validation.

The completed full local suite recorded **10 collected, 10 passed, 0 failed,
0 skipped, 0 errors**, `10 passed in 0.48s`. Ruff lint and formatting (42 files),
pip consistency, text/local links and tracked-worktree whitespace all exited 0.
Static actionlint and all ten unchanged locked wheel checks also exited 0.
Actual staged whitespace and manifest checks remain separate required gates.

A further focused regression covers JSON newline escapes: serialized `Appendix B`
followed by a newline had resembled a drive path to the byte-pattern scanner.
Read-only inspection confirmed the decoded carrier was private-free and exactly
equal to its saved sanitized snapshot. The scanner now inspects decoded JSON keys/
values recursively, rather than exempting the file or weakening path detection;
real private scalar paths remain rejected. The initial false-positive attempt is
retained as a failed diagnostic, not recast as a pass. The final complete suite
then recorded **11 collected, 11 passed, 0 failed/skipped/errors**, in 0.80s.
Ruff lint/format (42 files), pip consistency, text/local links, whitespace,
actionlint and all ten locked wheel checks again exited 0.

Repeat complete pytest, Ruff lint/format, pip consistency, lock/wheel integrity,
text/local links, actionlint, archive checks, per-format public validation,
privacy/contextual review, public derivative/candidate hashes and scope checks.
Then restage only authorized changes/new tests/necessary records and verify actual
index bytes and `git diff --cached --check` exit 0. No suppression is permitted.

## F. Scientific and original-evidence preservation

Private originals and original manifests remain byte-identical. Old failure text,
timestamps, exit codes, test counts and evidence identities remain preserved.
Public representation changes do not fabricate new measurements or replace old
failures with passes. The target-absence and later venv-creation relationship
remains the same symbolic target and original recorded ordering/outcomes.
The six mandatory deliverable requirements and all scientific requirements remain
unchanged. No formal interpretation was prematurely approved.

## G. Pre-hosted acceptance position

| Criterion | Position |
|---|---|
| AC00-01 | Preserved requirements; PASS within documentary scope |
| AC00-02 | Preserved RQs/scope/open decisions; PASS within documentary scope |
| AC00-03 | Accepted recorded same-host fresh reproduction; no cross-platform inference |
| AC00-04 | PARTIAL until successful exact-commit hosted CI is independently verified |
| AC00-05 | Evidence serialization corrected with explicit provenance; closure requires all final public/staged gates |
| AC00-06 | Approved baseline preserved before authorized initial commit; no unapproved remote action |

## H. Commit/hosted reporting and limitations

This document is prepared before the conditional commit. It invents no commit SHA,
push result, run/job ID, URL or hosted outcome. Those will be reported separately
after execution without silently editing verified committed files. If a hosted
gate fails, preserve evidence and stop; no extra unapproved corrective commit.
Only actual hosted success can close AC00-04. Final approval still belongs to the
user. Screening is bounded, not a secrecy guarantee; private custody is local,
not third-party certification, and no private archive is uploaded.

## I. Required next action and stop rule

Proceed with the previously authorized exact-message commit, origin/main push and
exact push-event hosted workflow verification only if every worktree and staged
gate passes. Preserve all earlier failures/receipts. Stop on a failed mandatory
gate. No force-push, history rewrite, tags/releases, visibility change, scientific
scope expansion or Phase 01 is authorized. After successful verification, stop
for the user's explicit final Phase 00 approval.
