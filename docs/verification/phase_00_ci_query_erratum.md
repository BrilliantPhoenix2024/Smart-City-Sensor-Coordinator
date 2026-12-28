# Phase 00 CI query provenance erratum — C00-01

**Date:** 2026-12-27 (Asia/Tehran).  
**Authority:** User message `PHASE 00 — AUTHORIZED CORRECTIVE ACTIONS`.  
**Phase state:** REVIEW PENDING; no final or conditional approval is implied.

## Historical finding and root cause

The original GitHub connector call supplied repository and commit SHA but omitted
the `event` argument. The implementation report and transcribed baseline record
incorrectly characterized the result as explicitly push-filtered. The root cause
was inferring a filter from an assumed connector default instead of recording the
actual request scope.

Affected historical references:

- `evidence/phase00/baseline.json`, `remote.baseline_workflow_query.event_scope`,
  and the limitations entry describing an empty push-event list.
- Original `reports/phases/phase_00_report.md`, section E: the command-summary
  row and the paragraph describing the baseline workflow query as push-event.
- Original evidence index entry EV00-BASE lacked a qualification of that label.

The original baseline record and all earlier command results remain unchanged.
The pre-correction report/index/environment/tracker are preserved byte-for-byte
under `evidence/phase00/corrections/history/project/`. The complete earlier audit
report, appendices and recorded evidence are preserved under `history/audit/`;
`history/archive_receipt.json` records source-to-copy paths and hashes. The older
historical statements are retained as history and must be read with this erratum.
Captured audit Markdown/code snapshots use `.md.txt`/`.py.txt` suffixes so their
examples are raw evidence rather than active project links/code; their bytes
are identical to the originals.

## Unfiltered, unspecified and explicitly push-filtered queries

A genuinely **unfiltered workflow-run query** sends no event restriction to the
underlying GitHub API and may include different trigger events, subject to other
filters and pagination. Omitting an argument at a connector interface does not
prove that the underlying API query was unfiltered: the connector may insert a
default. The current connector description states a `pull_request` default; this
does not establish which default applied to every historical connector version.

The defensible characterization of the original request is therefore:
**event not explicitly specified at the connector boundary**. It must not be
retroactively described as either demonstrably unfiltered or explicitly
push-filtered.

An **explicitly push-filtered query** supplies `event: "push"`. Its results are
restricted to runs associated with that trigger and the requested commit. The new
request in `evidence/phase00/corrections/push_query.json` explicitly supplies:

```json
{
  "repo_full_name": "BrilliantPhoenix2024/Smart-City-Sensor-Coordinator",
  "commit_sha": "ba5c296396b0acf82217fe6dfc6d599972d87469",
  "event": "push"
}
```

The exact connector tool name, request, start/completion UTC timestamps, complete
tool response and limitations are retained in that new record. The call completed
without a connector error and returned `workflow_runs: []`. A connector call has
no shell exit code; its recorded success/error indicator must not be confused
with the exit status of an executed workflow.

## Interpretation and limitations

The empty list is a point-in-time read-only observation, not successful hosted
CI. The connector returns at most 100 runs; the query is limited to the explicit
push event and the approved baseline SHA. It does not validate the uncommitted
candidate, search every event or retrospectively alter the original request.
No workflow was dispatched. AC00-04 remains PARTIAL until successful hosted
candidate CI is independently verified after separate authorization.
