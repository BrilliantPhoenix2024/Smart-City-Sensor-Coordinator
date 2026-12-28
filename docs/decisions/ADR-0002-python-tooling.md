# ADR-0002: Minimal isolated Python research tooling

**Status:** Implemented under Phase 00 authorization; review pending.  
**Date:** 2026-12-21 (Asia/Tehran).

## Context and alternatives

The available interpreter is CPython 3.13.16 on Windows x64. No application exists.
Using the standard-library venv and pip avoids requiring another package manager.
A src-layout distribution permits a meaningful installed-package smoke test.
Broader Python support or extra runtime libraries would be premature.

## Decision

Declare Python `>=3.13,<3.14`. Use venv and a complete pinned development/build
lock with official PyPI wheel hashes and `--require-hashes --only-binary=:all:`.
Install the local package with `--no-build-isolation --no-deps` only after the
locked setuptools/wheel tools are installed, preventing an unpinned build-tool
download. Version `0.0.0` denotes a scaffold, not a release.

Direct tools selected after official-source/metadata inspection: pip 26.3.1,
pytest 9.2.0, Ruff 0.17.8, setuptools 84.2.1, wheel 0.48.0. Their complete resolved
dependencies and Requires-Python metadata are recorded in
`evidence/phase00/dependency_sources.json`. Actual installation and pip check
determine compatibility, rather than assuming newest means compatible.
Colorama, required by pytest on Windows, is pinned on all platforms to keep one
development lock; it is not an application runtime dependency.

Configure pytest strict settings and Ruff E/F/I/UP/B plus formatting. Do not add a
type checker or coverage target before application behaviour exists. CI targets
Windows and Ubuntu on Python 3.13 with explicit venv isolation; actual hosted
results remain pending. UTF-8/LF policy is applied without staging files.

## Consequences and limits

No global packages change. Lock generation is an explicit maintenance operation,
never an installation step; dependency updates require review and re-verification.
The offline reproduction exercises a second clean venv on the same host, not
an independent machine. Cross-platform support remains unverified until run.
No Paho, broker or web framework is installed in Phase 00.

## Dated verification qualification — 2026-12-27, C00-02

The original paragraph above describes the intended same-host clean reproduction.
Its historical setup records did not explicitly establish target nonexistence,
so they alone do not independently prove pristine creation. The original ADR
bytes are archived under `evidence/phase00/corrections/history/project/`.
The authorized third environment has a UUID target and a separate timestamped
absence check before creation; its records are under
`evidence/phase00/corrections/fresh-environment/`. This new evidence does not
retroactively strengthen the old creation logs. Dependency versions, lock files,
Python target, scientific requirements and this tooling decision are unchanged.
