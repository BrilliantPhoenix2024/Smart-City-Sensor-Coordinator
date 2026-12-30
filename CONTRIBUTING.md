# Contribution and approval contract

Read the latest authorization, the two canonical Lean v2.0 governance documents,
phase tracker and original acceptance criteria; inspect the actual repository
before work. Master Prompt 01 section 2 is the user-confirmed working academic
baseline, not an independently authenticated or verbatim university proposal.
Preserve all fourteen phases, 88 criterion IDs/text, six mandatory deliverables,
research questions and approved formal requirements.

## Lean implementation and approval

Work within one explicitly authorized phase or migration. That authorization
covers ordinary in-scope technical fixes, bounded retries, meaningful tests and
necessary documentation. Prefer standard tools and existing compatible dependencies;
add abstractions, scripts or documents only for a concrete engineering need.
Stop for new requirements, normative model changes, material architecture/dependency
choices, publication/privacy/access/security concerns, destructive actions or an
unresolved mandatory blocker. Never change ACLs or weaken checks to obtain PASS.
Respect user edits; do not reset, stash or overwrite unrelated work.

Use English for code, comments, specifications, reports and commit messages;
communicate in Persian. Use UTF-8 and LF. Decisions changing formal behavior need
explicit approval and impacted requirements/tests; update model and code together.
Passing tests do not approve model semantics or a phase.

The prospective process is NOT STARTED -> IN PROGRESS -> REVIEW PENDING -> ACCEPTED,
with BLOCKED or REVISION REQUIRED when appropriate. Keep technical results separate
from user acceptance. Preserve earlier process states as dated history.

CodeMitRad Engineering Development Standard v1.0 uses the existing Master Prompts,
phase tracker, decision register and phase reports; do not copy competing templates.
Keep one Active Execution Checkpoint at the top of `docs/progress/phase_status.md`.
Record verified baseline, pre-existing changes, active authorization, evidence,
pending decisions and exact next action after milestones and before handoff.
After interruption reconcile actual files/Git state and revision-matched evidence
before resuming the first unfinished or invalidated step. Do not repeat valid
completed work or uncertain external operations. Read only relevant sections.

## Verification and concise evidence

Run relevant targeted tests and the complete existing regression suite, Ruff
lint/format, dependency consistency and required real broker/HTTP integrations.
Use isolated environments and hash-locked dependencies. Review scope, documentation,
privacy, structured evidence and Git whitespace. Preserve failures, experimental
raw data, units, seeds and missing observations; never invent metrics or results.
For the approved documentation-only migration, retain the verified 237-test
baseline; run documentation references, privacy/structured and whitespace checks.
Do not rerun technical regression without a technical change or invalidated evidence.

Write one concise English phase report with the unchanged criterion IDs, actual
results/evidence, meaningful limitations, Git/CI status and next action; give a
Persian summary. Detailed scientific artifacts remain detailed where required.
No mandatory A-I layout or new report for each small correction. Existing reports
and evidence remain history. Follow `docs/verification/evidence_publication_policy.md`:
protect private originals, keep historical manifests verifiable, and use current
privacy/structured checks rather than regenerating whole-source checksum ledgers.

Stage/commit/push requires explicit scoped authorization. Before committing,
review actual staged content and require staged privacy/structured checks plus
`git diff --cached --check` exit 0. After an authorized push verify the exact remote
SHA and successful required hosted jobs; queued, skipped, failed or unavailable
CI is not PASS. Do not force-push, amend accepted history or bypass checks.
Starting another phase, tags/releases and visibility changes need explicit permission.

## Current authorization

Phases 00-08 remain accepted; do not restart them for governance adoption. The
active checkpoint records Phase 08's previously satisfied conditional acceptance
and exact-SHA hosted evidence. Earlier phase/migration authorizations in historical
records and Master Prompt transition text retain their dated scope, not current
execution authority. Both Master Prompts and normative requirements remain unchanged.

The user's controlled migration approval covers only AGENTS.md, CONTRIBUTING.md,
docs/progress/phase_status.md, README.md, docs/acceptance_criteria.md,
docs/decisions/README.md and reports/phases/phase_08_report.md, with local verification.
Preserve `docs/experiments/` and all untracked files. DEC-11/DEC-12 remain OPEN and
Phase 09A remains REVIEW PENDING; this approval does not authorize its execution.
No staging, commit, push, branch change, publication, release or visibility change
is authorized. Stop at REVIEW_PENDING for explicit user review.
