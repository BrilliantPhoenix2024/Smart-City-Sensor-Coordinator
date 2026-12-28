# Phase 00 environment and reproducibility

## Supported scope

Target CPython 3.13.x. Actual local environment: CPython 3.13.16, Windows 10
10.0.19045, AMD64, Git 2.36.1.windows.1. Exact executable/platform, processor,
package versions and commands are in `evidence/phase00/`. Python's launcher
reported no registered installations although `python` on PATH worked; use the
verified PATH executable, not an assumed `py -3.13` registration.

No global installation is changed. Standard venv creation uses its bundled pip;
the hash-locked install then sets pip and all tools to the recorded versions.
No runtime dependencies, web framework, MQTT library or broker are required yet.

## Installation and verification

Use the PowerShell commands in the repository README. No environment activation
is required. Stop if `python --version` is outside 3.13.x. Each subprocess failure
must be checked; the verification runner returns nonzero on any failed check.
`scripts/record_command.py --output PATH -- COMMAND ...` can preserve command,
cwd, UTC timestamp, monotonic duration, stdout, stderr and actual exit code.

The actual first environment and an additional clean `.venv-repro` environment
are recorded separately. Offline reproduction uses:

```powershell
python -m venv .venv-repro
.\.venv-repro\Scripts\python.exe -m pip install --no-index --find-links .cache/lock-wheels --only-binary=:all: --require-hashes -r requirements-dev.lock
.\.venv-repro\Scripts\python.exe -m pip install --no-index --no-build-isolation --no-deps .
.\.venv-repro\Scripts\python.exe scripts/verify_phase00.py --output evidence/local/reproduction
```

The wheelhouse is a local ignored cache, not a committed distribution or an
availability guarantee. For another compatible platform download wheels from
PyPI using the same hashes; native Ruff wheels differ by platform. The lock lists
official non-yanked wheel hashes for each exact release, not arbitrary binaries.
Future deliberate regeneration uses `python scripts/lock_dependencies.py` with
an empty `.cache/lock-wheels` directory; it accesses PyPI and must be reviewed.
The direct input pins remain in `requirements-dev.in`. Transitive updates are
not automatically accepted; compare the regenerated lock and rerun checks.

## Checks and boundaries

The complete current suite contains the installed-distribution smoke test.
It invokes an isolated Python process from a temporary directory, detecting
accidental reliance on repository-path imports. It makes no FSM/actor claims.
Pytest temporary files are confined to the ignored repository `.cache/pytest`
directory: the shared host temporary directory was inaccessible during the first
run. Pytest owns and may clean this dedicated directory; do not store user data
there. The initial setup error is retained rather than counted as a passing test.
Ruff lint and format, pip check, LF/UTF-8 hygiene and local Markdown link checks
cover the scaffold. Git diff checks supplement checks of new untracked files.
Coverage and type checking are not configured in Phase 00; broker/API tests are
not applicable before their implementation phases. No old regression suite
existed at baseline.

CI config uses GitHub-hosted Windows/Ubuntu with Python 3.13, creates a venv,
installs the same lock, installs the package without dependency/build resolution,
and runs the checks. No workflow has been pushed or dispatched in this phase;
local validation is not hosted execution. See report for precise validation scope.

## Troubleshooting

- Network denied: retain the error; use authorized network access or an existing
  compatible wheelhouse. Do not silently drop hash checking or install globally.
- Unsupported Python/wheel: use the declared interpreter and platform or propose
  a separately reviewed support amendment. Do not suppress a failed installation.
- Git ownership checks in this execution environment: read-only commands were
  issued with explicit `--git-dir=.git --work-tree=.`; no permanent safe.directory
  or global Git configuration was changed.
- Stale package after a source change: repeat the noneditable local package
  installation before checking. Editable installs are not used in recorded runs.
