# Phase 00 — Public Evidence Privacy Remediation

## A. Authority, findings and status

**Date:** 2026-12-28 (Asia/Tehran). The user accepted the public-repository gate
findings and authorized private archival, sanitized public derivatives, manifests,
preventive controls and necessary Phase 00 verification. Conditional Phase 00
approval remains valid; final approval belongs to the user.

Original gate: 214 candidate files; 27 contained profile-path forms and 117
contained workspace-path forms (overlapping categories). Some records contained
unnecessary host details. The bounded credential screen found no matches, without
claiming a complete no-secrets guarantee. Root cause: raw local diagnostic
capture was correctly retained for provenance but had not been separated from
public distribution. Earlier token/key screens were insufficient publication
clearance for private paths and identifying metadata.

No stage/commit/push occurred while that gate was blocked. The approved governing
model is now **Private Original Evidence + Sanitized Public Evidence** for all
phases, without changing scientific requirements or acceptance criteria.

## B. Archive completeness, custody and access verification

All 214 original repository candidates and four external source/authorization/gate
documents were copied byte-for-byte before replacement. Every one of the 218
archived originals was verified against its original SHA-256. Original manifests,
historical failures, corrections, raw arguments/output, timestamps, outcomes and
evidence identifiers remain preserved. The existing original-copy receipts and
causal fresh-environment creation records are included.

The archive is outside the public Git repository, has a protected DACL restricted
to named custodian/execution identity plus system/administrators, and has no broad
Users/Everyone inheritance. Its locator/custody file is separately restricted.
Actual access identities, mappings and the exact archive location are private
custody documentation only. No private archive was uploaded. No only remaining
original copy was destroyed. The initial PowerShell directory invocation failed
on an unsupported parameter before copying; the retry used literal .NET directory
creation and successfully verified the protected DACL. This setup failure is
retained privately and is not disguised as an original successful command.

`evidence/public/private_archive_receipt.json` publishes only non-sensitive counts,
original identifiers/digests, custody-record digest and verification/access summary.
New local verification records also retain private originals before publication;
their individual public receipts provide original identifiers and SHA-256 values.

## C. Public derivatives and redaction categories

All 214 original relative identifiers are represented in the public redaction
manifest, including unchanged approved public sources. Changed records are
classified as derivatives/authorized prospective revisions. Categories include
private root substitution, temporary profile labels, unnecessary hardware/host
details, public metadata/classification and intentional LF representation.

Use the redaction manifest for exact transformation and generated-derivative
statistics; its source count is 214, with new generated records counted separately.
Public policy/tool/report files introduced by this authorization are new sources,
covered by the candidate manifest rather than invented historical originals.

Placeholders preserve relative relationships and command operations/options:
`<REPOSITORY_ROOT>`, `<WORKSPACE_ROOT>`, `<USER_HOME>`, `<TEMP_ROOT>`,
`<PRIVATE_ARCHIVE>`, `<PYTHON_BASE>` and applicable host/venv placeholders.
No actual private mapping is published. Values representing actual results,
exit codes, test counts, timestamps and dependency versions are preserved.
Non-sensitive Windows/Python/architecture details and intentional professional
author attribution remain. A derivative is never claimed to be an unchanged raw
record or an executable command without local placeholder bindings.

The target-absence and subsequent venv-creation records retain the same symbolic
target and actual ordering, successful exit codes and timestamps. Exact literal
bindings are privately retained and hash-verified. Public review establishes
that relationship; inspecting exact private bytes requires authorized custody
access. No fresh-environment historical precondition or outcome was fabricated.

## D. Manifests, provenance and scientific preservation

`evidence/public/redaction_manifest.json` maps original identifiers/digests to
actual public derivative bytes, categories and meaning assessment. Generated
verification derivatives carry their own original receipts and are included.
Original hash fields in historical inventories remain claims about private
original bytes; explicit publication metadata prevents treating them as current
public file digests. Original manifests remain privately immutable.

Only `evidence/public/candidate_manifest.json` verifies the current public
candidate. It includes the redaction manifest, approved new tools/docs and actual
public evidence; it excludes itself to avoid self-reference. Ignored private/
runtime/temp material is intentionally outside Git, not silently omitted public
evidence. Staged verification reads index blobs and compares their digests and
complete path set against the same manifest. A separately recorded private
freeze digest binds the candidate-manifest bytes before staging.

The governing prompts, working academic requirements, six mandatory deliverable
requirements, RQs, project scope, formal decision catalogue, dependency versions
and lock files are preserved. No FSM, MQTT, sensor simulation, SR, watchdog or
REST behaviour was implemented or scientifically validated. The three new
privacy unit tests and original packaging smoke test are infrastructure tests.

## E. Files changed, replaced and excluded

- Replaced identifying evidence text/JSON/XML/transcript representations with
  classified public derivatives after private-original completeness verification.
- Preserved historical relative evidence identifiers, original digest claims and
  failures with explicit interpretation/classification; no silent raw-record rewrite.
- Added `docs/verification/evidence_publication_policy.md`, public archive/redaction/
  candidate receipts and this report. Updated the evidence index, phase report,
  dated corrective-report interpretation and tracker for the user's actual
  conditional authorization/publication policy.
- Added `scripts/evidence_privacy.py` and three synthetic infrastructure unit tests;
  updated command recording, XML/environment publication and fresh-environment
  recording to preserve private originals and publish safe representations.
- Retired destructive historical-snapshot regeneration: the legacy snapshot entry
  now verifies instead of overwriting old evidence/manifests.
- Added an explicit public privacy/integrity CI step with existing dependencies.
- Updated contributor/agent/README guidance. No dependency or lock version changed.
- No private originals, mapping/locator/custody paths, venvs, caches, generated
  binaries or temporary artifacts are eligible for staging. The complete actual
  public path inventory and hashes are in the canonical candidate manifest.

## F. Verification commands and actual evidence

Exact commands, stdout/stderr, timestamps and exit codes are in
`evidence/public/verification/`, represented with symbolic private roots and
private-original receipts. Independent private-custody checks verify archived
bytes and public original-to-derivative traceability. The public gate summary
records only non-sensitive results. The actual staged gate is recorded separately
outside the frozen candidate to avoid self-referential content changes.

Required local commands:

```text
python scripts/verify_phase00.py --output evidence/public/verification
python scripts/evidence_privacy.py
python scripts/evidence_privacy.py --verify-manifests
python scripts/evidence_privacy.py --staged --verify-manifests
git diff --cached --check
```

The first local verification recorded **4 collected, 4 passed, 0 failed, 0 skipped,
0 errors** (one packaging smoke test and three privacy-control tests). Ruff lint
and format, pip consistency and text/local-link checks exited 0. No application
correctness is inferred. A source refinement to symbolize hosted Python tool-cache
roots is followed by final targeted/full checks before staging.

Final full local checks recorded **4 passed in 0.40s**, with zero failures/skips/
errors; Ruff lint/format (40 files formatted), pip consistency, text/local links
and whitespace all exited 0. Static actionlint, all ten wheel hashes and the
automated privacy screen also exited 0. Original archive verification covers 218
files. All 138 historical JSON payloads match the declared historical transform
after excluding only added publication metadata; actual values/outcomes are
preserved. Protected governing/research/lock/source-marker files remain identical.

One private comparison attempt initially exited 1 because it used the newly
introduced `<PYTHON_BASE>` binding to compare derivatives made with the earlier
approved user-root binding. Read-only comparison using that historical binding
set verified all 138 records with zero mismatches; no evidence bytes were changed
to conceal the diagnostic. This narrow false-positive resolution and the initial
attempt are retained in private custody and the public gate summary.

Final descendant ACL review initially flagged standard owner-scoped entries not
listed literally in the root ACL. A read-only SID/owner check established that
all 23 such entries are CREATOR OWNER / OWNER RIGHTS for already approved owners;
there are zero unapproved access grants. No permission was broadened to make
that diagnostic disappear. The initial comparison and resolution remain private
custody evidence. One historical XML derivative is explicitly represented with
LF line endings before staging; its raw original and original digest remain
private, while the public digest covers the normalized derivative.

Actionlint uses the existing checksum-verified 1.7.12 validator; locks are compared
against privately preserved original bytes; public derivative/candidate hashes
and archive completeness are verified. No dependency additions or version changes
are required. The completed gate summary is authoritative for final local results.

Staging/commit/push are conditional on all gates passing. Exact staged file count,
diff statistics, normalization/integrity, commit SHA, push verification and actual
hosted run/jobs will be reported after execution outside committed files. No such
future result is invented here.

## G. Acceptance matrix before hosted closure

| Criterion | Local/publication scope status | Qualification |
|---|---|---|
| AC00-01 | PASS | Six deliverable requirements and user-confirmed working baseline preserved |
| AC00-02 | PASS | RQs/scope/roadmap/risks unchanged; scientific decisions remain open |
| AC00-03 | PASS for recorded Windows/Python setup | Original third-venv evidence preserved privately; symbolic public relationship retained; no cross-platform inference yet |
| AC00-04 | PARTIAL | Local/static checks do not replace actual successful hosted candidate CI |
| AC00-05 | PASS subject to final publication gates | Approved private/public evidence process, transparent corrections and no application code |
| AC00-06 | PASS for verified local baseline/action scope | Baseline unchanged before authorized commit; no remote/visibility change permitted |

If the exact pushed commit's configured hosted jobs succeed and are independently
verified, AC00-04 may be reported PASS in the subsequent final report. Final Phase
00 approval still belongs to the user; CI success is not scientific validation.

## H. Detection limits and remaining conditions

The scanner covers candidate text/Markdown/JSON/XML/logs/manifests, common private
absolute/profile paths, token/key shapes, host/security identifiers and runtime
artifacts. Binary/non-UTF-8 data requires contextual review. A clean scan does not
guarantee no sensitive data or establish third-party publication rights. Contextual
review of all candidate/staged content remains required; no broad directory
exemptions mask historical records. The scanner's own detection expression was
handled narrowly as code, not by allowing real private paths.

The local archive is not uploaded; temporary hosted runtime captures are not
public artifacts. Durable future scientific raw evidence requires approved private
custody. Current original/public closure does not claim independent external
custody certification or byte-reproducible wheel builds. Hosted CI and final user
approval remain pending at the time this pre-commit document is frozen.

## I. Gate conclusion and authorized next sequence

Privacy remediation is implemented and original custody is verified. Complete
final worktree/privacy/integrity/quality gates, then inspect and recheck actual
staged blobs. Only on success use the one authorized exact commit message:

`chore: initialize smart city sensor coordinator project infrastructure`

Push only to existing origin/main and verify the actual push-event workflow and
every configured matrix job against the exact commit. Stop on any mandatory gate
failure; no unapproved corrective commit is allowed. Do not silently modify
committed documentation after verification; report any required later update and
request authorization. No final approval, Phase 01, tags/releases or visibility
change is authorized.
