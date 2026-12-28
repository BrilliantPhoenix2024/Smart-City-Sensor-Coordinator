# Phase 00 — Clean-Checkout Correction: Local Verification Blocker

## A. Phase, authority, status, baseline and environment

Report captured UTC: 2026-12-28T14:32:35.258087+00:00. Phase 00 remains REVIEW PENDING; verdict **BLOCKED**.
The user explicitly authorized a minimal clean-checkout fix, full gates, one
separate corrective commit and origin/main push only if every mandatory precommit
gate succeeds, and new exact-SHA push-event hosted verification. The same authority
requires stopping on any mandatory gate failure. That stopping condition was met.

Preflight verified clean main and independent remote-main equality at
`d21d3a9c1b2f5e46489b4640e8d299e20994a55d`; existing origin is
`https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator.git`.
The original academic baseline remains its parent
`ba5c296396b0acf82217fe6dfc6d599972d87469`. No baseline discrepancy was found.
Local run: Windows 10 build 19045, AMD64, CPython 3.13.16 in the existing
independently evidenced third isolated environment; pytest 9.2.0, pluggy 1.7.0.
No dependency version or installation was changed. No new hosted execution exists.

## B. Root causes, authorized correction and failed regression

Initial [commit d21d3a9](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/commit/d21d3a9c1b2f5e46489b4640e8d299e20994a55d)
genuinely failed [hosted push run 52313917270](https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator/actions/runs/52313917270).
Original job IDs: 161791157942 (Ubuntu/Python 3.13.18) and 161791158283
(Windows/Python 3.13.17). Each collected 11: 8 passed, 3 fixture setup errors,
0 assertion failures and 0 skips; pytest/verification exit 1. Final hosted privacy
checks were skipped. The original logs were read again through the GitHub connector.
They identify `.cache/pytest` creation failing because the global
`--basetemp=.cache/pytest` requires a missing parent (FileNotFoundError,
Linux errno 2 / Windows WinError 3). Existing ignored local state masked that
specific checkout prerequisite. The failed historical revision is not called PASS.

The uncommitted minimal fix removes only that global argument, preserving strict
config/markers, import mode, warnings, every test and all assertions. A new
`scripts/verify_clean_checkout.py` exports the Git-eligible working candidate into
a uniquely created source tree, excludes ignored state/Git metadata, verifies all
exported bytes, records target/cache absence, and runs the entire existing suite.
The workflow adds this verification to both matrix jobs before ordinary checks.
No scientific or operational requirement calls for a fixed basetemp location.

The first mandatory local clean-export regression then **FAILED** for a different
reason: `PermissionError: [WinError 5] Access is denied` enumerating
`<TEMP_ROOT>/pytest-of-<USER>`, the existing default pytest OS temporary root.
The trace fails in `os.scandir(root)` while pytest prepares `tmp_path`.
This is not the former missing `.cache` parent. Its cause is observed denied
directory access in the current execution context; no ACL/ownership or sandbox
root-cause diagnosis beyond the observed error has been established.

The mandatory stop was honored immediately. No cache deletion, permission change,
environment-variable override, privilege escalation, retry, altered assertion,
skip or replacement temporary-directory workaround was attempted. Only read-only
status/evidence inspection and this blocker documentation followed.

## C. Changed/created/deleted files

Existing changed files: `pyproject.toml` (remove basetemp),
`.github/workflows/ci.yml` (one full cache-free verification step),
`docs/environment.md` (prospective temporary-directory explanation),
`docs/progress/phase_status.md` and `docs/verification/evidence_index.md` (dated
authority, failure and pending state). New source: `scripts/verify_clean_checkout.py`.
New report: this file. New evidence: eight files under
`evidence/public/clean-checkout-fix/` listed in section G. No deletions.
The pre-failure draft report was preserved privately before this dated result.

All 276 previous committed files were saved privately before prospective updates;
all 218 original custody records were verified before changes. Historical reports,
original scientific documents, locks and source marker remain byte-identical.
No application behavior or dependency change was introduced. No existing user
cache or historical evidence was deleted. The current derivative/candidate
manifests were deliberately not refreshed after the failed gate: they still
describe the previous committed revision and do not validate this uncommitted draft.

## D. Complete acceptance matrix

The exact canonical requirements below remain unchanged. Documentary/historical
PASS statements do not close this failed corrective verification or grant approval.

| Criterion | Exact requirement | Evidence and actual result | Status / limitations |
|---|---|---|---|
| AC00-01 | Original brief and six mandatory deliverables accurately preserved. | docs/research_proposal.md and governance baseline; protected-byte comparison | PASS within documentary scope; all six final deliverable requirements preserved, not implemented. |
| AC00-02 | RQs, scope/exclusions, roadmap and risk register present; unresolved decisions labeled. | Research proposal, roadmap, risk register and decision log; protected-byte comparison | PASS within documentary scope; RQ1–RQ3, exclusions, phases 00–13 and open decisions unchanged. |
| AC00-03 | Reproducible clean environment setup documented and successfully exercised. | Historical evidence/phase00/corrections/fresh-environment/; new clean-export records | PASS for the previously evidenced same-host fresh venv setup/install only. New clean-source full-suite regression FAILED; no clean-checkout/cross-platform success inference. |
| AC00-04 | Smoke tests and Ruff pass; dependency consistency verified; CI configuration valid and hosted run status honestly recorded. | Original hosted failure plus evidence/public/clean-checkout-fix/clean-export.command.json | PARTIAL; new local test gate FAILED. Remaining local gates and new hosted verification NOT RUN. Only actual successful hosted correction can establish PASS. |
| AC00-05 | Evidence/logging/approval process established; no application coordinator logic written. | CONTRIBUTING.md, publication policy and historical receipts; preserved original bytes | PASS for established infrastructure-only approval/evidence process. New public/staged manifest/privacy gates NOT VERIFIED; draft not eligible for commit. |
| AC00-06 | Repository baseline, identity and visibility recorded when verifiable; no unauthorized remote changes. | Read-only preflight remote-main query and current local HEAD/status | PASS for baseline/identity and action scope; no new stage/commit/push/visibility operation. Corrective commit does not exist. |

## E. Exact verification commands, results and remaining checks

The isolated source export recorded target absence at
`2026-12-28T14:30:55.811361+00:00`, exit 0. After copying 279 eligible source
files it recorded `.cache` absence and exact per-file hash equality at
`2026-12-28T14:30:57.134027+00:00`, exit 0. Source inventory digest:
`61d1c5a0ef4b08463fcabf2601765b289c8581b2dbfbdf26a03c106a320cbb46`.
The count identifies that pre-execution snapshot; it is not the final candidate count.
The unique export is retained. It reuses an existing isolated installed interpreter;
it is equivalent clean source reproduction, not a new dependency installation.

The complete pytest invocation collected **11: 8 passed, 0 failed assertions,
3 setup errors, 0 skipped**, 1.11 seconds, exit **1**. The three tests requiring
`tmp_path` did not complete successfully: installed-package smoke, nested-JSON
creation/outcome preservation, XML namespace/special-character/idempotence.
The wrapper command also returned exit 1 and stopped the orchestration.
Exact sanitized argument vectors, UTC timestamps, duration and complete outputs
are in `clean-export.command.json` and `clean-export-run.json`; original raw
command evidence remains in private custody. The JUnit derivative and publication
receipt preserve actual error counts without publishing private path bindings.

Before mandatory execution, `python -m ruff format scripts/verify_clean_checkout.py`
in the isolated environment returned exit 0, `1 file left unchanged`. This was a
development formatting operation, not a successful lint or final format-check gate.
No lint/format PASS is inferred for the correction.

| Remaining check | Intended command | Actual result |
|---|---|---|
| Ordinary full suite / Ruff / pip / docs / worktree whitespace | `python scripts/verify_phase00.py --output <NEW_EVIDENCE_DIRECTORY>` | NOT RUN after failed mandatory regression |
| Ruff lint | `python -m ruff check .` | NOT RUN |
| Ruff format check | `python -m ruff format --check .` | NOT RUN |
| Dependency consistency | `python -m pip check` | NOT RUN; no versions changed |
| Lock/wheel integrity gate | `python scripts/verify_fresh_environment.py --wheel-check` | NOT RUN; lock files unchanged by read-only byte comparison |
| Documentation/local links | `python scripts/check_repository.py` | NOT RUN |
| Static CI validation | `.cache/tools/actionlint.exe -color -shellcheck= -pyflakes= .github/workflows/ci.yml` | NOT RUN; planned static scope excludes shellcheck/pyflakes |
| Privacy | `python scripts/evidence_privacy.py` | NOT RUN as final gate |
| Public manifests | `python scripts/evidence_privacy.py --verify-manifests` | NOT RUN; old manifests are stale for draft |
| Staged privacy/integrity | `python scripts/evidence_privacy.py --staged --verify-manifests` | NOT RUN; nothing staged |
| Worktree whitespace | `git diff --check` | NOT RUN as final gate |
| Staged whitespace | `git diff --cached --check` | NOT RUN; no corrective staging |
| New corrective hosted matrix | Exact new commit + explicit `event: push` query | NOT RUN; no new commit/push |

Not-run checks are pending, not silently counted as passes. Existing historical
11-pass evidence describes the earlier configuration only. No broker/application,
formal-proof, performance or coverage checks apply to this infrastructure fix.

## F. Scientific and historical preservation

The user-confirmed academic working brief remains distinct from an independently
authenticated/verbatim university proposal. The six required deliverables remain
FSM specification; asyncio coordinator using Paho and Flask/FastAPI; MQTT schema;
traceability table; latency/staleness report; observational-determinism reflection.
Research questions, scope/exclusions, roadmap, risk register, canonical acceptance
criteria, governing prompts, decision log, all prior reports, application-source
marker and dependency locks are byte-identical to the approved initial commit.
No unresolved FSM semantics were approved, resolved or implemented. These smoke
and evidence tests do not establish coordinator correctness or formal verification.

Old hosted and local failures remain historical facts. The new source export
has no inherited `.cache`, but its pytest fixture setup failed on a separate local
OS temporary-root access problem. No claim of successful clean-checkout or
cross-platform full-suite verification is warranted.

## G. Repository and evidence

Current branch: main. HEAD remains
`d21d3a9c1b2f5e46489b4640e8d299e20994a55d`. Remote main was independently read
at preflight and matched that SHA. No remote write was attempted in this correction.
No corrective commit SHA or new hosted run exists. The authorized message
`fix(ci): make pytest temporary directories clean-checkout safe` was not used
because its preconditions failed. No staging, commit, push, tag, release, history
rewrite, force operation, visibility or persistent Git configuration change occurred.

Current status and full untracked inventory are recorded below. Existing virtual
environments/caches remain ignored, untouched and unstaged. New original command
captures and exact private bindings remain outside Git. New public derivatives
are draft evidence and have not passed final privacy/integrity approval gates.
Their individual publication receipts do not substitute for candidate completeness.

```text
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   .github/workflows/ci.yml
	modified:   docs/environment.md
	modified:   docs/progress/phase_status.md
	modified:   docs/verification/evidence_index.md
	modified:   pyproject.toml

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	evidence/public/clean-checkout-fix/clean-export-run.json
	evidence/public/clean-checkout-fix/clean-export.command.json
	evidence/public/clean-checkout-fix/clean-export.export.json
	evidence/public/clean-checkout-fix/clean-export.json
	evidence/public/clean-checkout-fix/clean-export.precondition.json
	evidence/public/clean-checkout-fix/clean-export.xml
	evidence/public/clean-checkout-fix/clean-export.xml.publication.json
	evidence/public/clean-checkout-fix/history.json
	reports/phases/phase_00_clean_checkout_fix.md
	scripts/verify_clean_checkout.py

no changes added to commit (use "git add" and/or "git commit -a")
```

Tracked diff summary excludes untracked additions; the complete untracked listing
above is necessary to understand the full draft. The index is empty.

## H. Risks, limitations and recommendation

This correction is not ready to commit. Removing the fixed basetemp addresses the
original known missing-parent configuration, but the required clean-source run
did not pass in this execution context. Separate explicit authorization is needed
to investigate the default OS-temp access denial and choose any narrowly scoped
resolution/retry. Do not delete the user's temporary files or change ACLs without
specific approval. A controlled process-local temporary-root or execution-context
verification may be proposed for review; none has been implemented or executed.
Do not restore the broken global basetemp as a way to conceal clean-checkout failure.

After any separately approved resolution, preserve this failure, repeat every
mandatory gate, update candidate/derivative manifests, inspect actual staged
bytes, and verify a separately authorized exact corrective commit's new push run
on both platforms before AC00-04 can be PASS. No dependency or scientific change
is warranted by this report. Final Phase 00 approval remains solely the user's.

## I. Verdict and stop

**BLOCKED**. The first mandatory regression failed. All corrective changes remain
unstaged and uncommitted; AC00-04 remains **PARTIAL**. Stop and wait for explicit
authorization concerning the local default-temp access blocker and subsequent
verification. No Phase 01, application logic, release/tag or visibility change.

### Appendix: exact failed pytest command record

The following is a sanitized public derivative. Symbolic paths are not executable
private bindings; its raw original is privately retained with the recorded hash.

```json
{
  "command": [
    "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
    "-m",
    "pytest",
    "--junitxml",
    "<TEMP_ROOT>\\smartcity-clean-checkout-5rfjt6ya\\pytest.xml"
  ],
  "cwd": "<TEMP_ROOT>\\smartcity-clean-checkout-5rfjt6ya\\checkout",
  "started_utc": "2026-12-28T14:30:57.147758+00:00",
  "duration_seconds": 2.368863,
  "exit_code": 1,
  "stdout": "============================= test session starts =============================\nplatform win32 -- Python 3.13.16, pytest-9.2.0, pluggy-1.7.0\nrootdir: <TEMP_ROOT>\\smartcity-clean-checkout-5rfjt6ya\\checkout\nconfigfile: pyproject.toml\ntestpaths: tests\ncollected 11 items\n\ntests\\smoke\\test_installed_package.py E                                  [  9%]\ntests\\unit\\test_evidence_privacy.py E..                                  [ 36%]\ntests\\unit\\test_format_aware_evidence.py E......                         [100%]\n\n=================================== ERRORS ====================================\n____ ERROR at setup of test_installed_package_imports_without_source_path _____\n\ncls = <class '_pytest.runner.CallInfo'>\nfunc = <function call_and_report.<locals>.<lambda> at 0x0000019781569DA0>\nwhen = 'setup'\nreraise = (<class '_pytest.outcomes.Exit'>, <class 'KeyboardInterrupt'>)\n\n    @classmethod\n    def from_call(\n        cls,\n        func: Callable[[], TResult],\n        when: Literal[\"collect\", \"setup\", \"call\", \"teardown\"],\n        reraise: type[BaseException] | tuple[type[BaseException], ...] | None = None,\n    ) -> CallInfo[TResult]:\n        \"\"\"Call func, wrapping the result in a CallInfo.\n    \n        :param func:\n            The function to call. Called without arguments.\n        :type func: Callable[[], _pytest.runner.TResult]\n        :param when:\n            The phase in which the function is called.\n        :param reraise:\n            Exception or exceptions that shall propagate if raised by the\n            function, instead of being wrapped in the CallInfo.\n        \"\"\"\n        excinfo = None\n        instant = timing.Instant()\n        try:\n>           result: TResult | None = func()\n                                     ^^^^^^\n\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:361: \n_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:250: in <lambda>\n    lambda: runtest_hook(item=item, **kwds),\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_caller.py:197: in __call__\n    return self._hookexec(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_manager.py:183: in _hookexec\n    return self._inner_hookexec(hook_name, methods, kwargs, firstresult)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\logging.py:871: in pytest_runtest_setup\n    yield\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\capture.py:901: in pytest_runtest_setup\n    return (yield)\n            ^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:170: in pytest_runtest_setup\n    item.session._setupstate.setup(item)\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:536: in setup\n    col.setup()\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\python.py:1801: in setup\n    self._request._fillfixtures()\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:877: in _fillfixtures\n    item.funcargs[argname] = self.getfixturevalue(argname)\n                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:701: in getfixturevalue\n    fixturedef = self._get_active_fixturedef(argname)\n                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:797: in _get_active_fixturedef\n    fixturedef.execute(request=subrequest)\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1301: in execute\n    result: FixtureValue = ihook.pytest_fixture_setup(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_caller.py:197: in __call__\n    return self._hookexec(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_manager.py:183: in _hookexec\n    return self._inner_hookexec(hook_name, methods, kwargs, firstresult)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\setuponly.py:36: in pytest_fixture_setup\n    return (yield)\n            ^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1407: in pytest_fixture_setup\n    result = call_fixture_func(fixturefunc, request, kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1067: in call_fixture_func\n    fixture_result = next(generator)\n                     ^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:338: in tmp_path\n    path = _mk_tmp(request, tmp_path_factory)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:325: in _mk_tmp\n    return factory.mktemp(name, numbered=True)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:138: in mktemp\n    basename = self._ensure_relative_to_basetemp(basename)\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:118: in _ensure_relative_to_basetemp\n    if (self.getbasetemp() / basename).resolve().parent != self.getbasetemp():\n        ^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:253: in getbasetemp\n    basetemp = make_numbered_dir_with_cleanup(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:464: in make_numbered_dir_with_cleanup\n    raise e\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:445: in make_numbered_dir_with_cleanup\n    p = make_numbered_dir(root, prefix, mode)\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:272: in make_numbered_dir\n    max_existing = max(map(parse_num, find_suffixes(root, prefix)), default=-1)\n                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:231: in extract_suffixes\n    for entry in iter:\n                 ^^^^\n_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _\n\nroot = WindowsPath('<TEMP_ROOT>/pytest-of-<USER>')\nprefix = 'pytest-'\n\n    def find_prefixed(root: Path, prefix: str) -> Iterator[os.DirEntry[str]]:\n        \"\"\"Find all elements in root that begin with the prefix, case-insensitive.\"\"\"\n        l_prefix = prefix.lower()\n>       for x in os.scandir(root):\n                 ^^^^^^^^^^^^^^^^\nE       PermissionError: [WinError 5] Access is denied: '<TEMP_ROOT>\\\\pytest-of-<USER>'\n\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:219: PermissionError\n_ ERROR at setup of test_nested_json_preserves_creation_relationship_and_outcomes _\n\ncls = <class '_pytest.runner.CallInfo'>\nfunc = <function call_and_report.<locals>.<lambda> at 0x0000019781569A80>\nwhen = 'setup'\nreraise = (<class '_pytest.outcomes.Exit'>, <class 'KeyboardInterrupt'>)\n\n    @classmethod\n    def from_call(\n        cls,\n        func: Callable[[], TResult],\n        when: Literal[\"collect\", \"setup\", \"call\", \"teardown\"],\n        reraise: type[BaseException] | tuple[type[BaseException], ...] | None = None,\n    ) -> CallInfo[TResult]:\n        \"\"\"Call func, wrapping the result in a CallInfo.\n    \n        :param func:\n            The function to call. Called without arguments.\n        :type func: Callable[[], _pytest.runner.TResult]\n        :param when:\n            The phase in which the function is called.\n        :param reraise:\n            Exception or exceptions that shall propagate if raised by the\n            function, instead of being wrapped in the CallInfo.\n        \"\"\"\n        excinfo = None\n        instant = timing.Instant()\n        try:\n>           result: TResult | None = func()\n                                     ^^^^^^\n\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:361: \n_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:250: in <lambda>\n    lambda: runtest_hook(item=item, **kwds),\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_caller.py:197: in __call__\n    return self._hookexec(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_manager.py:183: in _hookexec\n    return self._inner_hookexec(hook_name, methods, kwargs, firstresult)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\logging.py:871: in pytest_runtest_setup\n    yield\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\capture.py:901: in pytest_runtest_setup\n    return (yield)\n            ^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:170: in pytest_runtest_setup\n    item.session._setupstate.setup(item)\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:536: in setup\n    col.setup()\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\python.py:1801: in setup\n    self._request._fillfixtures()\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:877: in _fillfixtures\n    item.funcargs[argname] = self.getfixturevalue(argname)\n                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:701: in getfixturevalue\n    fixturedef = self._get_active_fixturedef(argname)\n                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:797: in _get_active_fixturedef\n    fixturedef.execute(request=subrequest)\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1301: in execute\n    result: FixtureValue = ihook.pytest_fixture_setup(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_caller.py:197: in __call__\n    return self._hookexec(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_manager.py:183: in _hookexec\n    return self._inner_hookexec(hook_name, methods, kwargs, firstresult)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\setuponly.py:36: in pytest_fixture_setup\n    return (yield)\n            ^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1407: in pytest_fixture_setup\n    result = call_fixture_func(fixturefunc, request, kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1067: in call_fixture_func\n    fixture_result = next(generator)\n                     ^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:338: in tmp_path\n    path = _mk_tmp(request, tmp_path_factory)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:325: in _mk_tmp\n    return factory.mktemp(name, numbered=True)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:138: in mktemp\n    basename = self._ensure_relative_to_basetemp(basename)\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:118: in _ensure_relative_to_basetemp\n    if (self.getbasetemp() / basename).resolve().parent != self.getbasetemp():\n        ^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:253: in getbasetemp\n    basetemp = make_numbered_dir_with_cleanup(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:464: in make_numbered_dir_with_cleanup\n    raise e\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:445: in make_numbered_dir_with_cleanup\n    p = make_numbered_dir(root, prefix, mode)\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:272: in make_numbered_dir\n    max_existing = max(map(parse_num, find_suffixes(root, prefix)), default=-1)\n                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:231: in extract_suffixes\n    for entry in iter:\n                 ^^^^\n_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _\n\nroot = WindowsPath('<TEMP_ROOT>/pytest-of-<USER>')\nprefix = 'pytest-'\n\n    def find_prefixed(root: Path, prefix: str) -> Iterator[os.DirEntry[str]]:\n        \"\"\"Find all elements in root that begin with the prefix, case-insensitive.\"\"\"\n        l_prefix = prefix.lower()\n>       for x in os.scandir(root):\n                 ^^^^^^^^^^^^^^^^\nE       PermissionError: [WinError 5] Access is denied: '<TEMP_ROOT>\\\\pytest-of-<USER>'\n\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:219: PermissionError\n_ ERROR at setup of test_xml_values_namespaces_order_special_characters_and_idempotence _\n\ncls = <class '_pytest.runner.CallInfo'>\nfunc = <function call_and_report.<locals>.<lambda> at 0x000001978156AAC0>\nwhen = 'setup'\nreraise = (<class '_pytest.outcomes.Exit'>, <class 'KeyboardInterrupt'>)\n\n    @classmethod\n    def from_call(\n        cls,\n        func: Callable[[], TResult],\n        when: Literal[\"collect\", \"setup\", \"call\", \"teardown\"],\n        reraise: type[BaseException] | tuple[type[BaseException], ...] | None = None,\n    ) -> CallInfo[TResult]:\n        \"\"\"Call func, wrapping the result in a CallInfo.\n    \n        :param func:\n            The function to call. Called without arguments.\n        :type func: Callable[[], _pytest.runner.TResult]\n        :param when:\n            The phase in which the function is called.\n        :param reraise:\n            Exception or exceptions that shall propagate if raised by the\n            function, instead of being wrapped in the CallInfo.\n        \"\"\"\n        excinfo = None\n        instant = timing.Instant()\n        try:\n>           result: TResult | None = func()\n                                     ^^^^^^\n\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:361: \n_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:250: in <lambda>\n    lambda: runtest_hook(item=item, **kwds),\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_caller.py:197: in __call__\n    return self._hookexec(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_manager.py:183: in _hookexec\n    return self._inner_hookexec(hook_name, methods, kwargs, firstresult)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\logging.py:871: in pytest_runtest_setup\n    yield\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\capture.py:901: in pytest_runtest_setup\n    return (yield)\n            ^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:170: in pytest_runtest_setup\n    item.session._setupstate.setup(item)\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\runner.py:536: in setup\n    col.setup()\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\python.py:1801: in setup\n    self._request._fillfixtures()\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:877: in _fillfixtures\n    item.funcargs[argname] = self.getfixturevalue(argname)\n                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:701: in getfixturevalue\n    fixturedef = self._get_active_fixturedef(argname)\n                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:797: in _get_active_fixturedef\n    fixturedef.execute(request=subrequest)\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1301: in execute\n    result: FixtureValue = ihook.pytest_fixture_setup(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_caller.py:197: in __call__\n    return self._hookexec(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\pluggy\\_manager.py:183: in _hookexec\n    return self._inner_hookexec(hook_name, methods, kwargs, firstresult)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\setuponly.py:36: in pytest_fixture_setup\n    return (yield)\n            ^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1407: in pytest_fixture_setup\n    result = call_fixture_func(fixturefunc, request, kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\fixtures.py:1067: in call_fixture_func\n    fixture_result = next(generator)\n                     ^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:338: in tmp_path\n    path = _mk_tmp(request, tmp_path_factory)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:325: in _mk_tmp\n    return factory.mktemp(name, numbered=True)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:138: in mktemp\n    basename = self._ensure_relative_to_basetemp(basename)\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:118: in _ensure_relative_to_basetemp\n    if (self.getbasetemp() / basename).resolve().parent != self.getbasetemp():\n        ^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\tmpdir.py:253: in getbasetemp\n    basetemp = make_numbered_dir_with_cleanup(\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:464: in make_numbered_dir_with_cleanup\n    raise e\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:445: in make_numbered_dir_with_cleanup\n    p = make_numbered_dir(root, prefix, mode)\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:272: in make_numbered_dir\n    max_existing = max(map(parse_num, find_suffixes(root, prefix)), default=-1)\n                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:231: in extract_suffixes\n    for entry in iter:\n                 ^^^^\n_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _\n\nroot = WindowsPath('<TEMP_ROOT>/pytest-of-<USER>')\nprefix = 'pytest-'\n\n    def find_prefixed(root: Path, prefix: str) -> Iterator[os.DirEntry[str]]:\n        \"\"\"Find all elements in root that begin with the prefix, case-insensitive.\"\"\"\n        l_prefix = prefix.lower()\n>       for x in os.scandir(root):\n                 ^^^^^^^^^^^^^^^^\nE       PermissionError: [WinError 5] Access is denied: '<TEMP_ROOT>\\\\pytest-of-<USER>'\n\n<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Lib\\site-packages\\_pytest\\pathlib.py:219: PermissionError\n- generated xml file: <TEMP_ROOT>\\smartcity-clean-checkout-5rfjt6ya\\pytest.xml -\n=========================== short test summary info ===========================\nERROR tests/smoke/test_installed_package.py::test_installed_package_imports_without_source_path\nERROR tests/unit/test_evidence_privacy.py::test_nested_json_preserves_creation_relationship_and_outcomes\nERROR tests/unit/test_format_aware_evidence.py::test_xml_values_namespaces_order_special_characters_and_idempotence\n========================= 8 passed, 3 errors in 1.11s =========================\n",
  "stderr": "",
  "_publication": {
    "classification": "sanitized_public_derivative",
    "original_id": "generated/966983bcd392471fb5d238f3dc34e219",
    "original_sha256": "92b15722efaa93eed8ec43b5e0deb7d77ba4dfada2e13a4243bbea929a97efca",
    "redaction_categories": [
      "private_path_root",
      "temporary_user_identifier"
    ],
    "outcomes": "Actual outcomes preserved; roots are symbolic, not executable bindings"
  }
}
```
