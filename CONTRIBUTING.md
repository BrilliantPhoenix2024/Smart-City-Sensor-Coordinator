# Contribution and approval contract

Read both governance documents in `docs/governance/`, the current authorization,
phase tracker, acceptance matrix and actual Git state before work. Section 2 of
Master Prompt 01 is the user-confirmed working requirements baseline, not an
authenticated university document. A later explicit user instruction controls
the authorized scope; preserve its provenance.

The user-approved governing publication model is **Private Original Evidence +
Sanitized Public Evidence** for all phases. Follow
`docs/verification/evidence_publication_policy.md`. Preserve originals outside
public Git, verify custody/hashes, and publish classified derivatives only.
Working-tree and actual staged-byte privacy/integrity gates are both required.

Only Phase 00 implementation is authorized. Stop on a changed baseline or
unexpected user edits. Do not reset, stash, overwrite or silently amend accepted
work. Do not stage, commit, push, tag, release, change visibility or begin another
phase without explicit permission for that action. The repository is already
public and must remain so unless the user separately changes that instruction.

Use English for code, comments, specifications, reports and commit messages;
communicate with the user in Persian. Use UTF-8 and LF. Before a future authorized
commit, review index/worktree, intended files, whitespace and content checksums;
record any normalization and obtain approval of the concrete commit scope/message.

Decisions affecting formal behaviour require a proposed ADR, impacted requirement
and test IDs, and user approval before model and implementation change together.
Infrastructure decisions are documented for Phase 00 review; they do not approve
formal semantics. Never treat a passing test as user approval.

Process states: NOT STARTED -> AUTHORIZED -> IN PROGRESS -> REVIEW PENDING ->
APPROVED (or REVISION REQUIRED/BLOCKED) -> COMMITTED -> PUSHED -> VERIFIED/ACCEPTED.
CONDITIONAL closure requires an explicit approved limitation. Hosted CI pending
does not become PASS. Every phase report follows Master Prompt 01 sections A-I.

Evidence statuses: VERIFIED (with scope), PARTIAL, NOT VERIFIED, FAILED, PLANNED,
NOT APPLICABLE and BLOCKED. Keep failed attempts and qualification notes. Never
invent numbers, approvals, commits, coverage, citations or proof claims. Track
requirement -> formal ID -> implementation -> test/experiment -> raw evidence ->
bounded claim. Preserve original raw measurements, units, seeds and missing data.

Run the complete existing regression suite and relevant quality/integration checks
for each authorized phase. Broker tests must actually use a broker. Use clean
virtual environments; do not install globally. No application logic is allowed in
Phase 00. Release, license and academic publication decisions remain separate.
