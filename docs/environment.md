# Phase 00 environment and reproducibility

## Current Phase 03 environment — 2026-12-29

Phase 00 material below is historical and is not reopened. The current isolated
Phase 03 install adds Paho MQTT 2.1.0 and jsonschema 4.26.0 with their hash-locked
transitives. CPython 3.13.16/Windows 10 AMD64 and an existing Mosquitto 2.1.2 binary
are exercised locally. The fresh `.venv-phase03-review` target was explicitly
absent before creation; tool/runtime installation enforced hashes offline from
previously downloaded wheels. No global installation or existing broker changed.
See [sensor setup](sensor_simulation.md) and the [Phase 03 report](../reports/phases/phase_03_report.md).
Ubuntu/new hosted broker setup remains unverified until actual execution; multiple
Windows environments do not establish cross-platform reproducibility.

**Revision:** 2026-12-27, authorized C00-02. The pre-correction version is preserved
under `evidence/phase00/corrections/history/project/docs/environment.md`.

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

The first environment and the separately created `.venv-repro` environment are
recorded separately. Their historical creation logs do not explicitly record
destination nonexistence; they must not be used alone as proof of that stronger
precondition. Offline installation uses:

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

## Independently evidenced third environment — C00-02

The authorized correction uses `scripts/verify_fresh_environment.py`. It selects
a unique `.venv-phase00-c00-02-<uuid4>` path under the repository root, records the
exact path and base interpreter, then runs a separate timestamped command that
prints OS/Python and verifies `os.path.lexists(target) == False`. Failure stops
before creation. It then records `python -m venv TARGET`, verifies the actual
interpreter/prefix/base-prefix and `include-system-site-packages = false`, checks
every required cached wheel against both the existing lock and recorded source
hashes, and sequentially installs locked tools and the scaffold. A failure stops
without changing dependencies or locks. The previous environments are not reused,
cleared, copied or reinstalled by this process.

Actual run records are in `evidence/phase00/corrections/fresh-environment/`;
`plan.json` gives the exact UUID path and each numbered JSON gives command,
timestamp, output and exit code. The run uses the existing documented offline
wheelhouse route with `--require-hashes --only-binary=:all:`. It runs the complete
Phase 00 suite and quality checks. No global installation is changed.

For a separately authorized future repetition with a new evidence directory:

```powershell
python scripts/verify_fresh_environment.py --output evidence/local/fresh-verification
```

The script refuses to overwrite an existing evidence directory and never clears
an existing venv. The environment is ignored by `.venv-*/`. Multiple venvs on this
Windows/Python host do not demonstrate cross-platform reproducibility. Exact
results and scope limits are in the corrective-action and updated phase reports.

## Checks and boundaries

The complete current suite contains the installed-distribution smoke test.
It invokes an isolated Python process from a temporary directory, detecting
accidental reliance on repository-path imports. It makes no FSM/actor claims.
Historical setup used `--basetemp=.cache/pytest` after an initial host temporary
directory access error. Hosted run 52313917270 subsequently demonstrated that this
setting failed in clean checkouts lacking the `.cache` parent. Both failures remain
historical evidence. The authorized 2026-12-28 correction removes that global option;
pytest manages its own numbered directories rather than a fixed basetemp.
The subsequent local attempt exposed denied enumeration of the existing default
pytest OS-temp root (WinError 5); that failure remains unchanged in the evidence.
The later authorized remediation uses `scripts/pytest_environment.py` to create
a unique root, record its prior absence, and prove synthetic write/read/enumeration
before passing `PYTEST_DEBUG_TEMPROOT` in the pytest child environment only. Both
ordinary and clean-export verification use this helper. The parent environment,
existing user directories, Windows ACLs and ownership are unchanged. This does
not repair or establish the underlying cause of the original inaccessible root.
No user cache is deleted. Plain `python -m pytest` outside these verification
wrappers still uses the caller's ordinary OS-temp settings and may encounter the
same local restriction; use the documented verification scripts on this host.
`scripts/verify_clean_checkout.py` exports byte-verified Git-eligible source to a
unique temporary checkout, records `.cache` absence before the complete test suite,
and retains sanitized command/count/XML evidence. It reuses the isolated installed
interpreter; it is a fresh source export, not another dependency installation.
Ruff lint and format, pip check, LF/UTF-8 hygiene and local Markdown link checks
cover the scaffold. Git diff checks supplement checks of new untracked files.
Coverage and type checking are not configured in Phase 00; broker/API tests are
not applicable before their implementation phases. No old regression suite
existed at baseline.

CI config uses GitHub-hosted Windows/Ubuntu with Python 3.13, creates a venv,
installs the same lock, installs the package without dependency/build resolution,
and runs both cache-free regression and ordinary checks. The initial pushed commit
failed both hosted jobs; the original failure is not replaced by a corrected run.
See `../reports/phases/phase_00_clean_checkout_fix.md` for the corrective checkpoint;
only independently verified success on the corrective SHA can close AC00-04.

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
