<!-- Sanitized public derivative; original retained privately; see evidence/public/redaction_manifest.json. -->
# Phase 00 corrective command transcript

Date: 2026-12-27 (Asia/Tehran). Exact recorded argument vectors, UTC start times,
stdout/stderr and exit codes follow; historical records remain under history/.

## baseline.json/commands/head

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "rev-parse",
  "HEAD"
]
``````

UTC start: `not provided`; exit: **0**

stdout:

``````text
ba5c296396b0acf82217fe6dfc6d599972d87469
``````

stderr:

``````text

``````

## baseline.json/commands/branch

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "branch",
  "--show-current"
]
``````

UTC start: `not provided`; exit: **0**

stdout:

``````text
main
``````

stderr:

``````text

``````

## baseline.json/commands/index

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "diff",
  "--cached",
  "--name-status"
]
``````

UTC start: `not provided`; exit: **0**

stdout:

``````text

``````

stderr:

``````text

``````

## baseline.json/commands/remote

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "remote",
  "-v"
]
``````

UTC start: `not provided`; exit: **0**

stdout:

``````text
origin	https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator.git (fetch)
origin	https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator.git (push)
``````

stderr:

``````text

``````

## final_git.json/commands/head

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "rev-parse",
  "HEAD"
]
``````

UTC start: `2026-12-27T00:58:53.188057+00:00`; exit: **0**

stdout:

``````text
ba5c296396b0acf82217fe6dfc6d599972d87469
``````

stderr:

``````text

``````

## final_git.json/commands/branch

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "branch",
  "--show-current"
]
``````

UTC start: `2026-12-27T00:58:53.214711+00:00`; exit: **0**

stdout:

``````text
main
``````

stderr:

``````text

``````

## final_git.json/commands/index

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "diff",
  "--cached",
  "--name-status"
]
``````

UTC start: `2026-12-27T00:58:53.254507+00:00`; exit: **0**

stdout:

``````text

``````

stderr:

``````text

``````

## final_git.json/commands/status

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "status",
  "--porcelain=v1",
  "--untracked-files=all"
]
``````

UTC start: `2026-12-27T00:58:53.282425+00:00`; exit: **0**

stdout:

``````text
 M README.md
?? .editorconfig
?? .gitattributes
?? .github/workflows/ci.yml
?? .gitignore
?? AGENTS.md
?? CONTRIBUTING.md
?? academic/demonstration/.gitkeep
?? academic/examination/.gitkeep
?? academic/presentation/.gitkeep
?? academic/report/.gitkeep
?? academic/study_guides/.gitkeep
?? docs/acceptance_criteria.md
?? docs/architecture/.gitkeep
?? docs/decisions/ADR-0001-requirements-provenance.md
?? docs/decisions/ADR-0002-python-tooling.md
?? docs/decisions/README.md
?? docs/environment.md
?? docs/formal/.gitkeep
?? docs/governance/Smart_City_Master_Prompt_01_Governance.md
?? docs/governance/Smart_City_Master_Prompt_02_Phased_Roadmap.md
?? docs/progress/phase_00_authorization.md
?? docs/progress/phase_00_corrections_authorization.md
?? docs/progress/phase_status.md
?? docs/project_roadmap.md
?? docs/protocols/.gitkeep
?? docs/research_proposal.md
?? docs/risk_register.md
?? docs/sources.md
?? docs/verification/evidence_index.md
?? docs/verification/phase_00_ci_query_erratum.md
?? evidence/phase00/01-lock-generation.json
?? evidence/phase00/02-create-environment.json
?? evidence/phase00/03-install-locked-tools.json
?? evidence/phase00/04-install-project.json
?? evidence/phase00/05-fetch-validator.json
?? evidence/phase00/06-create-reproduction.json
?? evidence/phase00/07-initial-lint.json
?? evidence/phase00/08-initial-format.json
?? evidence/phase00/09-reproduction-tools.json
?? evidence/phase00/10-text-check-initial.json
?? evidence/phase00/11-main-suite.json
?? evidence/phase00/12-reproduction-project.json
?? evidence/phase00/13-main-corrected-suite.json
?? evidence/phase00/14-reproduction-suite.json
?? evidence/phase00/15-final-suite.json
?? evidence/phase00/actionlint-tool.json
?? evidence/phase00/baseline.json
?? evidence/phase00/checks-corrected/environment.json
?? evidence/phase00/checks-corrected/git-whitespace.json
?? evidence/phase00/checks-corrected/pip-check.json
?? evidence/phase00/checks-corrected/pytest.json
?? evidence/phase00/checks-corrected/pytest.xml
?? evidence/phase00/checks-corrected/repository-check.json
?? evidence/phase00/checks-corrected/ruff-format.json
?? evidence/phase00/checks-corrected/ruff-lint.json
?? evidence/phase00/checks-corrected/summary.json
?? evidence/phase00/checks-final/environment.json
?? evidence/phase00/checks-final/git-whitespace.json
?? evidence/phase00/checks-final/pip-check.json
?? evidence/phase00/checks-final/pytest.json
?? evidence/phase00/checks-final/pytest.xml
?? evidence/phase00/checks-final/repository-check.json
?? evidence/phase00/checks-final/ruff-format.json
?? evidence/phase00/checks-final/ruff-lint.json
?? evidence/phase00/checks-final/summary.json
?? evidence/phase00/checks-initial/environment.json
?? evidence/phase00/checks-initial/git-whitespace.json
?? evidence/phase00/checks-initial/pip-check.json
?? evidence/phase00/checks-initial/pytest.json
?? evidence/phase00/checks-initial/pytest.xml
?? evidence/phase00/checks-initial/repository-check.json
?? evidence/phase00/checks-initial/ruff-format.json
?? evidence/phase00/checks-initial/ruff-lint.json
?? evidence/phase00/checks-initial/summary.json
?? evidence/phase00/ci-static-validation.json
?? evidence/phase00/corrections/baseline.json
?? evidence/phase00/corrections/command_transcript.md
?? evidence/phase00/corrections/file_manifest.json
?? evidence/phase00/corrections/final_git.json
?? evidence/phase00/corrections/fresh-environment/01-target-absent.json
?? evidence/phase00/corrections/fresh-environment/02-create-venv.json
?? evidence/phase00/corrections/fresh-environment/03-interpreter-isolation.json
?? evidence/phase00/corrections/fresh-environment/04-wheel-hashes.json
?? evidence/phase00/corrections/fresh-environment/05-install-locked-tools.json
?? evidence/phase00/corrections/fresh-environment/06-install-project.json
?? evidence/phase00/corrections/fresh-environment/07-phase00-suite.json
?? evidence/phase00/corrections/fresh-environment/checks/environment.json
?? evidence/phase00/corrections/fresh-environment/checks/git-whitespace.json
?? evidence/phase00/corrections/fresh-environment/checks/pip-check.json
?? evidence/phase00/corrections/fresh-environment/checks/pytest.json
?? evidence/phase00/corrections/fresh-environment/checks/pytest.xml
?? evidence/phase00/corrections/fresh-environment/checks/repository-check.json
?? evidence/phase00/corrections/fresh-environment/checks/ruff-format.json
?? evidence/phase00/corrections/fresh-environment/checks/ruff-lint.json
?? evidence/phase00/corrections/fresh-environment/checks/summary.json
?? evidence/phase00/corrections/fresh-environment/plan.json
?? evidence/phase00/corrections/fresh-environment/step_status.json
?? evidence/phase00/corrections/fresh_environment_run.json
?? evidence/phase00/corrections/history/archive_receipt.json
?? evidence/phase00/corrections/history/audit/audit_driver.py.txt
?? evidence/phase00/corrections/history/audit/build_appendices.py.txt
?? evidence/phase00/corrections/history/audit/commands/actionlint-version.json
?? evidence/phase00/corrections/history/audit/commands/actionlint.json
?? evidence/phase00/corrections/history/audit/commands/git-branch.json
?? evidence/phase00/corrections/history/audit/commands/git-diff-stat.json
?? evidence/phase00/corrections/history/audit/commands/git-diff.json
?? evidence/phase00/corrections/history/audit/commands/git-head.json
?? evidence/phase00/corrections/history/audit/commands/git-history.json
?? evidence/phase00/corrections/history/audit/commands/git-ignored.json
?? evidence/phase00/corrections/history/audit/commands/git-index.json
?? evidence/phase00/corrections/history/audit/commands/git-remote.json
?? evidence/phase00/corrections/history/audit/commands/git-status-after.json
?? evidence/phase00/corrections/history/audit/commands/git-status-long.json
?? evidence/phase00/corrections/history/audit/commands/git-status.json
?? evidence/phase00/corrections/history/audit/commands/git-tags.json
?? evidence/phase00/corrections/history/audit/commands/git-tracked.json
?? evidence/phase00/corrections/history/audit/commands/git-untracked.json
?? evidence/phase00/corrections/history/audit/commands/git-whitespace.json
?? evidence/phase00/corrections/history/audit/commands/main-environment.json
?? evidence/phase00/corrections/history/audit/commands/main-locked-dry-run.json
?? evidence/phase00/corrections/history/audit/commands/main-pip-check.json
?? evidence/phase00/corrections/history/audit/commands/main-pytest.json
?? evidence/phase00/corrections/history/audit/commands/main-ruff-format-retry.json
?? evidence/phase00/corrections/history/audit/commands/main-ruff-format.json
?? evidence/phase00/corrections/history/audit/commands/main-ruff-lint-retry.json
?? evidence/phase00/corrections/history/audit/commands/main-ruff-lint.json
?? evidence/phase00/corrections/history/audit/commands/repository-text-links.json
?? evidence/phase00/corrections/history/audit/commands/reproduction-environment.json
?? evidence/phase00/corrections/history/audit/commands/reproduction-locked-dry-run.json
?? evidence/phase00/corrections/history/audit/commands/reproduction-pip-check.json
?? evidence/phase00/corrections/history/audit/commands/reproduction-pytest.json
?? evidence/phase00/corrections/history/audit/commands/reproduction-ruff-format-retry.json
?? evidence/phase00/corrections/history/audit/commands/reproduction-ruff-format.json
?? evidence/phase00/corrections/history/audit/commands/reproduction-ruff-lint-retry.json
?? evidence/phase00/corrections/history/audit/commands/reproduction-ruff-lint.json
?? evidence/phase00/corrections/history/audit/complete_document_contents.md.txt
?? evidence/phase00/corrections/history/audit/complete_repository_inventory.md.txt
?? evidence/phase00/corrections/history/audit/document-inspection.json
?? evidence/phase00/corrections/history/audit/exact_command_transcript.md.txt
?? evidence/phase00/corrections/history/audit/integrity-after.json
?? evidence/phase00/corrections/history/audit/integrity-before.json
?? evidence/phase00/corrections/history/audit/inventory.json
?? evidence/phase00/corrections/history/audit/main-pytest.xml
?? evidence/phase00/corrections/history/audit/main-venv-config.json
?? evidence/phase00/corrections/history/audit/phase_00_preapproval_audit_report.md.txt
?? evidence/phase00/corrections/history/audit/remote-audit.json
?? evidence/phase00/corrections/history/audit/reproduction-pytest.xml
?? evidence/phase00/corrections/history/audit/reproduction-venv-config.json
?? evidence/phase00/corrections/history/audit/retry_ruff.py.txt
?? evidence/phase00/corrections/history/audit/ruff-retry-summary.json
?? evidence/phase00/corrections/history/audit/secret-screen.json
?? evidence/phase00/corrections/history/audit/summary.json
?? evidence/phase00/corrections/history/audit/validator-integrity.json
?? evidence/phase00/corrections/history/audit/wheel-hashes.json
?? evidence/phase00/corrections/history/project/docs/decisions/ADR-0002-python-tooling.md
?? evidence/phase00/corrections/history/project/docs/environment.md
?? evidence/phase00/corrections/history/project/docs/progress/phase_status.md
?? evidence/phase00/corrections/history/project/docs/verification/evidence_index.md
?? evidence/phase00/corrections/history/project/reports/phases/phase_00_report.md
?? evidence/phase00/corrections/push_query.json
?? evidence/phase00/corrections/regression/checks/environment.json
?? evidence/phase00/corrections/regression/checks/git-whitespace.json
?? evidence/phase00/corrections/regression/checks/pip-check.json
?? evidence/phase00/corrections/regression/checks/pytest.json
?? evidence/phase00/corrections/regression/checks/pytest.xml
?? evidence/phase00/corrections/regression/checks/repository-check.json
?? evidence/phase00/corrections/regression/checks/ruff-format.json
?? evidence/phase00/corrections/regression/checks/ruff-lint.json
?? evidence/phase00/corrections/regression/checks/summary.json
?? evidence/phase00/corrections/regression/ci_static.json
?? evidence/phase00/corrections/regression/completion_verification.json
?? evidence/phase00/corrections/regression/final_documentation_check.json
?? evidence/phase00/corrections/regression/git_whitespace_reliable.json
?? evidence/phase00/corrections/regression/scope_verification.json
?? evidence/phase00/corrections/regression_run.json
?? evidence/phase00/dependency_sources.json
?? evidence/phase00/document_audit.json
?? evidence/phase00/file_manifest.json
?? evidence/phase00/final_git.json
?? evidence/phase00/reproduction/environment.json
?? evidence/phase00/reproduction/git-whitespace.json
?? evidence/phase00/reproduction/pip-check.json
?? evidence/phase00/reproduction/pytest.json
?? evidence/phase00/reproduction/pytest.xml
?? evidence/phase00/reproduction/repository-check.json
?? evidence/phase00/reproduction/ruff-format.json
?? evidence/phase00/reproduction/ruff-lint.json
?? evidence/phase00/reproduction/summary.json
?? evidence/phase00/text_normalization.json
?? experiments/figures/.gitkeep
?? experiments/results/.gitkeep
?? experiments/scenarios/.gitkeep
?? experiments/scripts/.gitkeep
?? infrastructure/mosquitto/.gitkeep
?? pyproject.toml
?? reports/phases/phase_00_corrective_actions.md
?? reports/phases/phase_00_report.md
?? requirements-dev.in
?? requirements-dev.lock
?? scripts/check_repository.py
?? scripts/fetch_actionlint.py
?? scripts/lock_dependencies.py
?? scripts/record_command.py
?? scripts/snapshot_phase00.py
?? scripts/verify_fresh_environment.py
?? scripts/verify_phase00.py
?? src/smart_city/__init__.py
?? tests/determinism/.gitkeep
?? tests/formal/.gitkeep
?? tests/integration/.gitkeep
?? tests/resilience/.gitkeep
?? tests/smoke/test_installed_package.py
?? tests/unit/.gitkeep
``````

stderr:

``````text

``````

## final_git.json/commands/status_long

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "status",
  "--untracked-files=all"
]
``````

UTC start: `2026-12-27T00:58:53.326723+00:00`; exit: **0**

stdout:

``````text
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   README.md

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.editorconfig
	.gitattributes
	.github/workflows/ci.yml
	.gitignore
	AGENTS.md
	CONTRIBUTING.md
	academic/demonstration/.gitkeep
	academic/examination/.gitkeep
	academic/presentation/.gitkeep
	academic/report/.gitkeep
	academic/study_guides/.gitkeep
	docs/acceptance_criteria.md
	docs/architecture/.gitkeep
	docs/decisions/ADR-0001-requirements-provenance.md
	docs/decisions/ADR-0002-python-tooling.md
	docs/decisions/README.md
	docs/environment.md
	docs/formal/.gitkeep
	docs/governance/Smart_City_Master_Prompt_01_Governance.md
	docs/governance/Smart_City_Master_Prompt_02_Phased_Roadmap.md
	docs/progress/phase_00_authorization.md
	docs/progress/phase_00_corrections_authorization.md
	docs/progress/phase_status.md
	docs/project_roadmap.md
	docs/protocols/.gitkeep
	docs/research_proposal.md
	docs/risk_register.md
	docs/sources.md
	docs/verification/evidence_index.md
	docs/verification/phase_00_ci_query_erratum.md
	evidence/phase00/01-lock-generation.json
	evidence/phase00/02-create-environment.json
	evidence/phase00/03-install-locked-tools.json
	evidence/phase00/04-install-project.json
	evidence/phase00/05-fetch-validator.json
	evidence/phase00/06-create-reproduction.json
	evidence/phase00/07-initial-lint.json
	evidence/phase00/08-initial-format.json
	evidence/phase00/09-reproduction-tools.json
	evidence/phase00/10-text-check-initial.json
	evidence/phase00/11-main-suite.json
	evidence/phase00/12-reproduction-project.json
	evidence/phase00/13-main-corrected-suite.json
	evidence/phase00/14-reproduction-suite.json
	evidence/phase00/15-final-suite.json
	evidence/phase00/actionlint-tool.json
	evidence/phase00/baseline.json
	evidence/phase00/checks-corrected/environment.json
	evidence/phase00/checks-corrected/git-whitespace.json
	evidence/phase00/checks-corrected/pip-check.json
	evidence/phase00/checks-corrected/pytest.json
	evidence/phase00/checks-corrected/pytest.xml
	evidence/phase00/checks-corrected/repository-check.json
	evidence/phase00/checks-corrected/ruff-format.json
	evidence/phase00/checks-corrected/ruff-lint.json
	evidence/phase00/checks-corrected/summary.json
	evidence/phase00/checks-final/environment.json
	evidence/phase00/checks-final/git-whitespace.json
	evidence/phase00/checks-final/pip-check.json
	evidence/phase00/checks-final/pytest.json
	evidence/phase00/checks-final/pytest.xml
	evidence/phase00/checks-final/repository-check.json
	evidence/phase00/checks-final/ruff-format.json
	evidence/phase00/checks-final/ruff-lint.json
	evidence/phase00/checks-final/summary.json
	evidence/phase00/checks-initial/environment.json
	evidence/phase00/checks-initial/git-whitespace.json
	evidence/phase00/checks-initial/pip-check.json
	evidence/phase00/checks-initial/pytest.json
	evidence/phase00/checks-initial/pytest.xml
	evidence/phase00/checks-initial/repository-check.json
	evidence/phase00/checks-initial/ruff-format.json
	evidence/phase00/checks-initial/ruff-lint.json
	evidence/phase00/checks-initial/summary.json
	evidence/phase00/ci-static-validation.json
	evidence/phase00/corrections/baseline.json
	evidence/phase00/corrections/command_transcript.md
	evidence/phase00/corrections/file_manifest.json
	evidence/phase00/corrections/final_git.json
	evidence/phase00/corrections/fresh-environment/01-target-absent.json
	evidence/phase00/corrections/fresh-environment/02-create-venv.json
	evidence/phase00/corrections/fresh-environment/03-interpreter-isolation.json
	evidence/phase00/corrections/fresh-environment/04-wheel-hashes.json
	evidence/phase00/corrections/fresh-environment/05-install-locked-tools.json
	evidence/phase00/corrections/fresh-environment/06-install-project.json
	evidence/phase00/corrections/fresh-environment/07-phase00-suite.json
	evidence/phase00/corrections/fresh-environment/checks/environment.json
	evidence/phase00/corrections/fresh-environment/checks/git-whitespace.json
	evidence/phase00/corrections/fresh-environment/checks/pip-check.json
	evidence/phase00/corrections/fresh-environment/checks/pytest.json
	evidence/phase00/corrections/fresh-environment/checks/pytest.xml
	evidence/phase00/corrections/fresh-environment/checks/repository-check.json
	evidence/phase00/corrections/fresh-environment/checks/ruff-format.json
	evidence/phase00/corrections/fresh-environment/checks/ruff-lint.json
	evidence/phase00/corrections/fresh-environment/checks/summary.json
	evidence/phase00/corrections/fresh-environment/plan.json
	evidence/phase00/corrections/fresh-environment/step_status.json
	evidence/phase00/corrections/fresh_environment_run.json
	evidence/phase00/corrections/history/archive_receipt.json
	evidence/phase00/corrections/history/audit/audit_driver.py.txt
	evidence/phase00/corrections/history/audit/build_appendices.py.txt
	evidence/phase00/corrections/history/audit/commands/actionlint-version.json
	evidence/phase00/corrections/history/audit/commands/actionlint.json
	evidence/phase00/corrections/history/audit/commands/git-branch.json
	evidence/phase00/corrections/history/audit/commands/git-diff-stat.json
	evidence/phase00/corrections/history/audit/commands/git-diff.json
	evidence/phase00/corrections/history/audit/commands/git-head.json
	evidence/phase00/corrections/history/audit/commands/git-history.json
	evidence/phase00/corrections/history/audit/commands/git-ignored.json
	evidence/phase00/corrections/history/audit/commands/git-index.json
	evidence/phase00/corrections/history/audit/commands/git-remote.json
	evidence/phase00/corrections/history/audit/commands/git-status-after.json
	evidence/phase00/corrections/history/audit/commands/git-status-long.json
	evidence/phase00/corrections/history/audit/commands/git-status.json
	evidence/phase00/corrections/history/audit/commands/git-tags.json
	evidence/phase00/corrections/history/audit/commands/git-tracked.json
	evidence/phase00/corrections/history/audit/commands/git-untracked.json
	evidence/phase00/corrections/history/audit/commands/git-whitespace.json
	evidence/phase00/corrections/history/audit/commands/main-environment.json
	evidence/phase00/corrections/history/audit/commands/main-locked-dry-run.json
	evidence/phase00/corrections/history/audit/commands/main-pip-check.json
	evidence/phase00/corrections/history/audit/commands/main-pytest.json
	evidence/phase00/corrections/history/audit/commands/main-ruff-format-retry.json
	evidence/phase00/corrections/history/audit/commands/main-ruff-format.json
	evidence/phase00/corrections/history/audit/commands/main-ruff-lint-retry.json
	evidence/phase00/corrections/history/audit/commands/main-ruff-lint.json
	evidence/phase00/corrections/history/audit/commands/repository-text-links.json
	evidence/phase00/corrections/history/audit/commands/reproduction-environment.json
	evidence/phase00/corrections/history/audit/commands/reproduction-locked-dry-run.json
	evidence/phase00/corrections/history/audit/commands/reproduction-pip-check.json
	evidence/phase00/corrections/history/audit/commands/reproduction-pytest.json
	evidence/phase00/corrections/history/audit/commands/reproduction-ruff-format-retry.json
	evidence/phase00/corrections/history/audit/commands/reproduction-ruff-format.json
	evidence/phase00/corrections/history/audit/commands/reproduction-ruff-lint-retry.json
	evidence/phase00/corrections/history/audit/commands/reproduction-ruff-lint.json
	evidence/phase00/corrections/history/audit/complete_document_contents.md.txt
	evidence/phase00/corrections/history/audit/complete_repository_inventory.md.txt
	evidence/phase00/corrections/history/audit/document-inspection.json
	evidence/phase00/corrections/history/audit/exact_command_transcript.md.txt
	evidence/phase00/corrections/history/audit/integrity-after.json
	evidence/phase00/corrections/history/audit/integrity-before.json
	evidence/phase00/corrections/history/audit/inventory.json
	evidence/phase00/corrections/history/audit/main-pytest.xml
	evidence/phase00/corrections/history/audit/main-venv-config.json
	evidence/phase00/corrections/history/audit/phase_00_preapproval_audit_report.md.txt
	evidence/phase00/corrections/history/audit/remote-audit.json
	evidence/phase00/corrections/history/audit/reproduction-pytest.xml
	evidence/phase00/corrections/history/audit/reproduction-venv-config.json
	evidence/phase00/corrections/history/audit/retry_ruff.py.txt
	evidence/phase00/corrections/history/audit/ruff-retry-summary.json
	evidence/phase00/corrections/history/audit/secret-screen.json
	evidence/phase00/corrections/history/audit/summary.json
	evidence/phase00/corrections/history/audit/validator-integrity.json
	evidence/phase00/corrections/history/audit/wheel-hashes.json
	evidence/phase00/corrections/history/project/docs/decisions/ADR-0002-python-tooling.md
	evidence/phase00/corrections/history/project/docs/environment.md
	evidence/phase00/corrections/history/project/docs/progress/phase_status.md
	evidence/phase00/corrections/history/project/docs/verification/evidence_index.md
	evidence/phase00/corrections/history/project/reports/phases/phase_00_report.md
	evidence/phase00/corrections/push_query.json
	evidence/phase00/corrections/regression/checks/environment.json
	evidence/phase00/corrections/regression/checks/git-whitespace.json
	evidence/phase00/corrections/regression/checks/pip-check.json
	evidence/phase00/corrections/regression/checks/pytest.json
	evidence/phase00/corrections/regression/checks/pytest.xml
	evidence/phase00/corrections/regression/checks/repository-check.json
	evidence/phase00/corrections/regression/checks/ruff-format.json
	evidence/phase00/corrections/regression/checks/ruff-lint.json
	evidence/phase00/corrections/regression/checks/summary.json
	evidence/phase00/corrections/regression/ci_static.json
	evidence/phase00/corrections/regression/completion_verification.json
	evidence/phase00/corrections/regression/final_documentation_check.json
	evidence/phase00/corrections/regression/git_whitespace_reliable.json
	evidence/phase00/corrections/regression/scope_verification.json
	evidence/phase00/corrections/regression_run.json
	evidence/phase00/dependency_sources.json
	evidence/phase00/document_audit.json
	evidence/phase00/file_manifest.json
	evidence/phase00/final_git.json
	evidence/phase00/reproduction/environment.json
	evidence/phase00/reproduction/git-whitespace.json
	evidence/phase00/reproduction/pip-check.json
	evidence/phase00/reproduction/pytest.json
	evidence/phase00/reproduction/pytest.xml
	evidence/phase00/reproduction/repository-check.json
	evidence/phase00/reproduction/ruff-format.json
	evidence/phase00/reproduction/ruff-lint.json
	evidence/phase00/reproduction/summary.json
	evidence/phase00/text_normalization.json
	experiments/figures/.gitkeep
	experiments/results/.gitkeep
	experiments/scenarios/.gitkeep
	experiments/scripts/.gitkeep
	infrastructure/mosquitto/.gitkeep
	pyproject.toml
	reports/phases/phase_00_corrective_actions.md
	reports/phases/phase_00_report.md
	requirements-dev.in
	requirements-dev.lock
	scripts/check_repository.py
	scripts/fetch_actionlint.py
	scripts/lock_dependencies.py
	scripts/record_command.py
	scripts/snapshot_phase00.py
	scripts/verify_fresh_environment.py
	scripts/verify_phase00.py
	src/smart_city/__init__.py
	tests/determinism/.gitkeep
	tests/formal/.gitkeep
	tests/integration/.gitkeep
	tests/resilience/.gitkeep
	tests/smoke/test_installed_package.py
	tests/unit/.gitkeep

no changes added to commit (use "git add" and/or "git commit -a")
``````

stderr:

``````text

``````

## final_git.json/commands/tracked

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "ls-files"
]
``````

UTC start: `2026-12-27T00:58:53.758014+00:00`; exit: **0**

stdout:

``````text
README.md
``````

stderr:

``````text

``````

## final_git.json/commands/tracked_diff

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "diff",
  "--stat"
]
``````

UTC start: `2026-12-27T00:58:53.815516+00:00`; exit: **0**

stdout:

``````text
 README.md | 77 ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++-
 1 file changed, 76 insertions(+), 1 deletion(-)
``````

stderr:

``````text

``````

## final_git.json/commands/whitespace

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "diff",
  "--check"
]
``````

UTC start: `2026-12-27T00:58:53.847443+00:00`; exit: **0**

stdout:

``````text

``````

stderr:

``````text

``````

## final_git.json/commands/remote

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "remote",
  "-v"
]
``````

UTC start: `2026-12-27T00:58:53.876696+00:00`; exit: **0**

stdout:

``````text
origin	https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator.git (fetch)
origin	https://github.com/BrilliantPhoenix2024/Smart-City-Sensor-Coordinator.git (push)
``````

stderr:

``````text

``````

## fresh-environment/01-target-absent.json

``````json
[
  "<USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe",
  "-c",
  "import json,os,platform,sys; from pathlib import Path; from datetime import datetime,timezone; target=Path('<REPOSITORY_ROOT>\\\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403'); absent=not os.path.lexists(target); print(json.dumps({'recorded_utc':datetime.now(timezone.utc).isoformat(),'os':platform.platform(),'python':sys.version,'base_executable':sys.executable,'target':str(target),'target_exists':not absent,'target_absent':absent},indent=2)); raise SystemExit(0 if absent else 1)"
]
``````

UTC start: `2026-12-27T00:52:22.196536+00:00`; exit: **0**

stdout:

``````text
{
  "recorded_utc": "2026-12-27T00:52:22.284990+00:00",
  "os": "Windows-10-10.0.19045-SP0",
  "python": "3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]",
  "base_executable": "<USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe",
  "target": "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403",
  "target_exists": false,
  "target_absent": true
}
``````

stderr:

``````text

``````

## fresh-environment/02-create-venv.json

``````json
[
  "<USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe",
  "-m",
  "venv",
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403"
]
``````

UTC start: `2026-12-27T00:52:22.372530+00:00`; exit: **0**

stdout:

``````text

``````

stderr:

``````text

``````

## fresh-environment/03-interpreter-isolation.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-I",
  "-c",
  "import json,sys; from pathlib import Path; expected=Path('<REPOSITORY_ROOT>\\\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403').resolve(); cfg=(expected/'pyvenv.cfg').read_text(); isolated=Path(sys.prefix).resolve()==expected and sys.prefix!=sys.base_prefix and 'include-system-site-packages = false' in cfg and sys.version_info[:2]==(3,13); print(json.dumps({'executable':sys.executable,'prefix':sys.prefix,'base_prefix':sys.base_prefix,'python':sys.version,'venv_config':cfg,'isolation_verified':isolated},indent=2)); raise SystemExit(0 if isolated else 1)"
]
``````

UTC start: `2026-12-27T00:52:42.694455+00:00`; exit: **0**

stdout:

``````text
{
  "executable": "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "prefix": "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403",
  "base_prefix": "<USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313",
  "python": "3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]",
  "venv_config": "home = <USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\ninclude-system-site-packages = false\nversion = 3.13.16\nexecutable = <USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe\ncommand = <USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe -m venv <REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\n",
  "isolation_verified": true
}
``````

stderr:

``````text

``````

## fresh-environment/04-wheel-hashes.json

``````json
[
  "<USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe",
  "<REPOSITORY_ROOT>\\scripts\\verify_fresh_environment.py",
  "--wheel-check"
]
``````

UTC start: `2026-12-27T00:52:43.230619+00:00`; exit: **0**

stdout:

``````text
{
  "recorded_utc": "2026-12-27T00:52:44.261691+00:00",
  "wheels": [
    {
      "name": "colorama",
      "version": "0.4.6",
      "wheel": "colorama-0.4.6-py2.py3-none-any.whl",
      "sha256": "4f1d9991f5acc0ca119f9d443620b77f9d6b33703e51011c16baf57afb285fc6",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "iniconfig",
      "version": "2.3.1",
      "wheel": "iniconfig-2.3.1-py3-none-any.whl",
      "sha256": "9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "packaging",
      "version": "26.4",
      "wheel": "packaging-26.4-py3-none-any.whl",
      "sha256": "81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "pip",
      "version": "26.3.1",
      "wheel": "pip-26.3.1-py3-none-any.whl",
      "sha256": "5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "pluggy",
      "version": "1.7.0",
      "wheel": "pluggy-1.7.0-py3-none-any.whl",
      "sha256": "7dd7b0d8832ba3cb632c306926ded123429211b83641b35dc5c41ad2d34f9bec",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "pygments",
      "version": "2.21.0",
      "wheel": "pygments-2.21.0-py3-none-any.whl",
      "sha256": "2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "pytest",
      "version": "9.2.0",
      "wheel": "pytest-9.2.0-py3-none-any.whl",
      "sha256": "07acdcf88ec174f907dc01af70bf52d49b014bbab03faeeade31c96b18c2e588",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "ruff",
      "version": "0.17.8",
      "wheel": "ruff-0.17.8-py3-none-win_amd64.whl",
      "sha256": "8113402adfdac5d658656755bc8c56f457d28a9396aa6668c97d14df7f6a46d2",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "setuptools",
      "version": "84.2.1",
      "wheel": "setuptools-84.2.1-py3-none-any.whl",
      "sha256": "ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "wheel",
      "version": "0.48.0",
      "wheel": "wheel-0.48.0-py3-none-any.whl",
      "sha256": "3217dcc807155e45db462d7ef2431f5ddda0d7273b700d05a67b271ceb1287ab",
      "matches_source_receipt_and_lock": true
    }
  ],
  "all_valid": true,
  "scope": "Recorded official metadata and unchanged lock"
}
``````

stderr:

``````text

``````

## fresh-environment/05-install-locked-tools.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "pip",
  "install",
  "--no-index",
  "--find-links",
  ".cache/lock-wheels",
  "--only-binary=:all:",
  "--require-hashes",
  "-r",
  "requirements-dev.lock"
]
``````

UTC start: `2026-12-27T00:52:44.278619+00:00`; exit: **0**

stdout:

``````text
Looking in links: .cache/lock-wheels
Processing .\.cache\lock-wheels\colorama-0.4.6-py2.py3-none-any.whl (from -r requirements-dev.lock (line 6))
Processing .\.cache\lock-wheels\iniconfig-2.3.1-py3-none-any.whl (from -r requirements-dev.lock (line 9))
Processing .\.cache\lock-wheels\packaging-26.4-py3-none-any.whl (from -r requirements-dev.lock (line 12))
Processing .\.cache\lock-wheels\pip-26.3.1-py3-none-any.whl (from -r requirements-dev.lock (line 15))
Processing .\.cache\lock-wheels\pluggy-1.7.0-py3-none-any.whl (from -r requirements-dev.lock (line 18))
Processing .\.cache\lock-wheels\pygments-2.21.0-py3-none-any.whl (from -r requirements-dev.lock (line 21))
Processing .\.cache\lock-wheels\pytest-9.2.0-py3-none-any.whl (from -r requirements-dev.lock (line 24))
Processing .\.cache\lock-wheels\ruff-0.17.8-py3-none-win_amd64.whl (from -r requirements-dev.lock (line 27))
Processing .\.cache\lock-wheels\setuptools-84.2.1-py3-none-any.whl (from -r requirements-dev.lock (line 46))
Processing .\.cache\lock-wheels\wheel-0.48.0-py3-none-any.whl (from -r requirements-dev.lock (line 49))
Installing collected packages: setuptools, ruff, Pygments, pluggy, pip, packaging, iniconfig, colorama, wheel, pytest
  Attempting uninstall: pip
    Found existing installation: pip 26.2.1
    Uninstalling pip-26.2.1:
      Successfully uninstalled pip-26.2.1

Successfully installed Pygments-2.21.0 colorama-0.4.6 iniconfig-2.3.1 packaging-26.4 pip-26.3.1 pluggy-1.7.0 pytest-9.2.0 ruff-0.17.8 setuptools-84.2.1 wheel-0.48.0
``````

stderr:

``````text

``````

## fresh-environment/06-install-project.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "pip",
  "install",
  "--no-index",
  "--no-build-isolation",
  "--no-deps",
  "."
]
``````

UTC start: `2026-12-27T00:53:42.234603+00:00`; exit: **0**

stdout:

``````text
Processing .\.
  Preparing metadata (pyproject.toml): started
  Preparing metadata (pyproject.toml): finished with status 'done'
Building wheels for collected packages: smart-city-sensor-coordinator
  Building wheel for smart-city-sensor-coordinator (pyproject.toml): started
  Building wheel for smart-city-sensor-coordinator (pyproject.toml): finished with status 'done'
  Created wheel for smart-city-sensor-coordinator: filename=smart_city_sensor_coordinator-0.0.0-py3-none-any.whl size=3209 sha256=487736fb75e82ce670634c8a20c48ef6e751dad5b10ff4263d862f0d6538bceb
  Stored in directory: <TEMP_ROOT>\pip-ephem-wheel-cache-nwb863fb\wheels\0b\98\e7\b8062c5d1f194ba0bee93a7aa96c5d269f0dad7c57d046c866
Successfully built smart-city-sensor-coordinator
Installing collected packages: smart-city-sensor-coordinator
Successfully installed smart-city-sensor-coordinator-0.0.0
``````

stderr:

``````text

``````

## fresh-environment/07-phase00-suite.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "scripts/verify_phase00.py",
  "--output",
  "<REPOSITORY_ROOT>\\evidence\\phase00\\corrections\\fresh-environment\\checks"
]
``````

UTC start: `2026-12-27T00:53:51.109246+00:00`; exit: **0**

stdout:

``````text
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\pytest.json: exit 0
============================= test session starts =============================
platform win32 -- Python 3.13.16, pytest-9.2.0, pluggy-1.7.0
rootdir: <REPOSITORY_ROOT>
configfile: pyproject.toml
testpaths: tests
collected 1 item

tests\smoke\test_installed_package.py .                                  [100%]

- generated xml file: <REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\pytest.xml -
============================== 1 passed in 1.25s ==============================
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\ruff-lint.json: exit 0
All checks passed!
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\ruff-format.json: exit 0
33 files already formatted
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\pip-check.json: exit 0
No broken requirements found.
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\repository-check.json: exit 0
Inspected 189 reviewable repository files (Git ignored caches excluded).
Text/link errors: 0
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\git-whitespace.json: exit 0
hint: core.useBuiltinFSMonitor=true is deprecated;please set core.fsmonitor=true instead
hint: Disable this message with "git config advice.useCoreFSMonitorConfig false"
error: daemon terminated
``````

stderr:

``````text

``````

## fresh-environment/checks/git-whitespace.json

``````json
[
  "git",
  "--git-dir=.git",
  "--work-tree=.",
  "diff",
  "--check"
]
``````

UTC start: `2026-12-27T00:53:59.012339+00:00`; exit: **0**

stdout:

``````text

``````

stderr:

``````text
hint: core.useBuiltinFSMonitor=true is deprecated;please set core.fsmonitor=true instead
hint: Disable this message with "git config advice.useCoreFSMonitorConfig false"
error: daemon terminated
``````

## fresh-environment/checks/pip-check.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "pip",
  "check"
]
``````

UTC start: `2026-12-27T00:53:56.072540+00:00`; exit: **0**

stdout:

``````text
No broken requirements found.
``````

stderr:

``````text

``````

## fresh-environment/checks/pytest.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "pytest",
  "--junitxml",
  "<REPOSITORY_ROOT>\\evidence\\phase00\\corrections\\fresh-environment\\checks\\pytest.xml"
]
``````

UTC start: `2026-12-27T00:53:51.511616+00:00`; exit: **0**

stdout:

``````text
============================= test session starts =============================
platform win32 -- Python 3.13.16, pytest-9.2.0, pluggy-1.7.0
rootdir: <REPOSITORY_ROOT>
configfile: pyproject.toml
testpaths: tests
collected 1 item

tests\smoke\test_installed_package.py .                                  [100%]

- generated xml file: <REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\pytest.xml -
============================== 1 passed in 1.25s ==============================
``````

stderr:

``````text

``````

## fresh-environment/checks/repository-check.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "scripts/check_repository.py"
]
``````

UTC start: `2026-12-27T00:53:57.322378+00:00`; exit: **0**

stdout:

``````text
Inspected 189 reviewable repository files (Git ignored caches excluded).
Text/link errors: 0
``````

stderr:

``````text

``````

## fresh-environment/checks/ruff-format.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "ruff",
  "format",
  "--check",
  "."
]
``````

UTC start: `2026-12-27T00:53:55.418781+00:00`; exit: **0**

stdout:

``````text
33 files already formatted
``````

stderr:

``````text

``````

## fresh-environment/checks/ruff-lint.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "ruff",
  "check",
  "."
]
``````

UTC start: `2026-12-27T00:53:53.568583+00:00`; exit: **0**

stdout:

``````text
All checks passed!
``````

stderr:

``````text

``````

## fresh_environment_run.json

``````json
[
  "python",
  "scripts/verify_fresh_environment.py",
  "--output",
  "evidence/phase00/corrections/fresh-environment"
]
``````

UTC start: `2026-12-27T00:52:21.974954+00:00`; exit: **0**

stdout:

``````text
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\01-target-absent.json: exit 0
{
  "recorded_utc": "2026-12-27T00:52:22.284990+00:00",
  "os": "Windows-10-10.0.19045-SP0",
  "python": "3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]",
  "base_executable": "<USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe",
  "target": "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403",
  "target_exists": false,
  "target_absent": true
}
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\02-create-venv.json: exit 0
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\03-interpreter-isolation.json: exit 0
{
  "executable": "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "prefix": "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403",
  "base_prefix": "<USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313",
  "python": "3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]",
  "venv_config": "home = <USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\ninclude-system-site-packages = false\nversion = 3.13.16\nexecutable = <USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe\ncommand = <USER_HOME>\\AppData\\Local\\Programs\\Python\\Python313\\python.exe -m venv <REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\n",
  "isolation_verified": true
}
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\04-wheel-hashes.json: exit 0
{
  "recorded_utc": "2026-12-27T00:52:44.261691+00:00",
  "wheels": [
    {
      "name": "colorama",
      "version": "0.4.6",
      "wheel": "colorama-0.4.6-py2.py3-none-any.whl",
      "sha256": "4f1d9991f5acc0ca119f9d443620b77f9d6b33703e51011c16baf57afb285fc6",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "iniconfig",
      "version": "2.3.1",
      "wheel": "iniconfig-2.3.1-py3-none-any.whl",
      "sha256": "9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "packaging",
      "version": "26.4",
      "wheel": "packaging-26.4-py3-none-any.whl",
      "sha256": "81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "pip",
      "version": "26.3.1",
      "wheel": "pip-26.3.1-py3-none-any.whl",
      "sha256": "5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "pluggy",
      "version": "1.7.0",
      "wheel": "pluggy-1.7.0-py3-none-any.whl",
      "sha256": "7dd7b0d8832ba3cb632c306926ded123429211b83641b35dc5c41ad2d34f9bec",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "pygments",
      "version": "2.21.0",
      "wheel": "pygments-2.21.0-py3-none-any.whl",
      "sha256": "2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "pytest",
      "version": "9.2.0",
      "wheel": "pytest-9.2.0-py3-none-any.whl",
      "sha256": "07acdcf88ec174f907dc01af70bf52d49b014bbab03faeeade31c96b18c2e588",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "ruff",
      "version": "0.17.8",
      "wheel": "ruff-0.17.8-py3-none-win_amd64.whl",
      "sha256": "8113402adfdac5d658656755bc8c56f457d28a9396aa6668c97d14df7f6a46d2",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "setuptools",
      "version": "84.2.1",
      "wheel": "setuptools-84.2.1-py3-none-any.whl",
      "sha256": "ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2",
      "matches_source_receipt_and_lock": true
    },
    {
      "name": "wheel",
      "version": "0.48.0",
      "wheel": "wheel-0.48.0-py3-none-any.whl",
      "sha256": "3217dcc807155e45db462d7ef2431f5ddda0d7273b700d05a67b271ceb1287ab",
      "matches_source_receipt_and_lock": true
    }
  ],
  "all_valid": true,
  "scope": "Recorded official metadata and unchanged lock"
}
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\05-install-locked-tools.json: exit 0
Looking in links: .cache/lock-wheels
Processing .\.cache\lock-wheels\colorama-0.4.6-py2.py3-none-any.whl (from -r requirements-dev.lock (line 6))
Processing .\.cache\lock-wheels\iniconfig-2.3.1-py3-none-any.whl (from -r requirements-dev.lock (line 9))
Processing .\.cache\lock-wheels\packaging-26.4-py3-none-any.whl (from -r requirements-dev.lock (line 12))
Processing .\.cache\lock-wheels\pip-26.3.1-py3-none-any.whl (from -r requirements-dev.lock (line 15))
Processing .\.cache\lock-wheels\pluggy-1.7.0-py3-none-any.whl (from -r requirements-dev.lock (line 18))
Processing .\.cache\lock-wheels\pygments-2.21.0-py3-none-any.whl (from -r requirements-dev.lock (line 21))
Processing .\.cache\lock-wheels\pytest-9.2.0-py3-none-any.whl (from -r requirements-dev.lock (line 24))
Processing .\.cache\lock-wheels\ruff-0.17.8-py3-none-win_amd64.whl (from -r requirements-dev.lock (line 27))
Processing .\.cache\lock-wheels\setuptools-84.2.1-py3-none-any.whl (from -r requirements-dev.lock (line 46))
Processing .\.cache\lock-wheels\wheel-0.48.0-py3-none-any.whl (from -r requirements-dev.lock (line 49))
Installing collected packages: setuptools, ruff, Pygments, pluggy, pip, packaging, iniconfig, colorama, wheel, pytest
  Attempting uninstall: pip
    Found existing installation: pip 26.2.1
    Uninstalling pip-26.2.1:
      Successfully uninstalled pip-26.2.1

Successfully installed Pygments-2.21.0 colorama-0.4.6 iniconfig-2.3.1 packaging-26.4 pip-26.3.1 pluggy-1.7.0 pytest-9.2.0 ruff-0.17.8 setuptools-84.2.1 wheel-0.48.0
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\06-install-project.json: exit 0
Processing .\.
  Preparing metadata (pyproject.toml): started
  Preparing metadata (pyproject.toml): finished with status 'done'
Building wheels for collected packages: smart-city-sensor-coordinator
  Building wheel for smart-city-sensor-coordinator (pyproject.toml): started
  Building wheel for smart-city-sensor-coordinator (pyproject.toml): finished with status 'done'
  Created wheel for smart-city-sensor-coordinator: filename=smart_city_sensor_coordinator-0.0.0-py3-none-any.whl size=3209 sha256=487736fb75e82ce670634c8a20c48ef6e751dad5b10ff4263d862f0d6538bceb
  Stored in directory: <TEMP_ROOT>\pip-ephem-wheel-cache-nwb863fb\wheels\0b\98\e7\b8062c5d1f194ba0bee93a7aa96c5d269f0dad7c57d046c866
Successfully built smart-city-sensor-coordinator
Installing collected packages: smart-city-sensor-coordinator
Successfully installed smart-city-sensor-coordinator-0.0.0
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\07-phase00-suite.json: exit 0
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\pytest.json: exit 0
============================= test session starts =============================
platform win32 -- Python 3.13.16, pytest-9.2.0, pluggy-1.7.0
rootdir: <REPOSITORY_ROOT>
configfile: pyproject.toml
testpaths: tests
collected 1 item

tests\smoke\test_installed_package.py .                                  [100%]

- generated xml file: <REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\pytest.xml -
============================== 1 passed in 1.25s ==============================
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\ruff-lint.json: exit 0
All checks passed!
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\ruff-format.json: exit 0
33 files already formatted
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\pip-check.json: exit 0
No broken requirements found.
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\repository-check.json: exit 0
Inspected 189 reviewable repository files (Git ignored caches excluded).
Text/link errors: 0
<REPOSITORY_ROOT>\evidence\phase00\corrections\fresh-environment\checks\git-whitespace.json: exit 0
hint: core.useBuiltinFSMonitor=true is deprecated;please set core.fsmonitor=true instead
hint: Disable this message with "git config advice.useCoreFSMonitorConfig false"
error: daemon terminated
Fresh environment fully recorded: <REPOSITORY_ROOT>\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403
``````

stderr:

``````text

``````

## regression/checks/git-whitespace.json

``````json
[
  "git",
  "--git-dir=.git",
  "--work-tree=.",
  "diff",
  "--check"
]
``````

UTC start: `2026-12-27T00:55:32.824680+00:00`; exit: **0**

stdout:

``````text

``````

stderr:

``````text
hint: core.useBuiltinFSMonitor=true is deprecated;please set core.fsmonitor=true instead
hint: Disable this message with "git config advice.useCoreFSMonitorConfig false"
error: daemon terminated
``````

## regression/checks/pip-check.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "pip",
  "check"
]
``````

UTC start: `2026-12-27T00:55:30.499920+00:00`; exit: **0**

stdout:

``````text
No broken requirements found.
``````

stderr:

``````text

``````

## regression/checks/pytest.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "pytest",
  "--junitxml",
  "<REPOSITORY_ROOT>\\evidence\\phase00\\corrections\\regression\\checks\\pytest.xml"
]
``````

UTC start: `2026-12-27T00:55:29.407925+00:00`; exit: **0**

stdout:

``````text
============================= test session starts =============================
platform win32 -- Python 3.13.16, pytest-9.2.0, pluggy-1.7.0
rootdir: <REPOSITORY_ROOT>
configfile: pyproject.toml
testpaths: tests
collected 1 item

tests\smoke\test_installed_package.py .                                  [100%]

- generated xml file: <REPOSITORY_ROOT>\evidence\phase00\corrections\regression\checks\pytest.xml -
============================== 1 passed in 0.29s ==============================
``````

stderr:

``````text

``````

## regression/checks/repository-check.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "scripts/check_repository.py"
]
``````

UTC start: `2026-12-27T00:55:32.015020+00:00`; exit: **0**

stdout:

``````text
Inspected 201 reviewable repository files (Git ignored caches excluded).
Text/link errors: 0
``````

stderr:

``````text

``````

## regression/checks/ruff-format.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "ruff",
  "format",
  "--check",
  "."
]
``````

UTC start: `2026-12-27T00:55:30.354289+00:00`; exit: **0**

stdout:

``````text
34 files already formatted
``````

stderr:

``````text

``````

## regression/checks/ruff-lint.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "-m",
  "ruff",
  "check",
  "."
]
``````

UTC start: `2026-12-27T00:55:30.224729+00:00`; exit: **0**

stdout:

``````text
All checks passed!
``````

stderr:

``````text

``````

## regression/ci_static.json

``````json
[
  ".cache\\tools\\actionlint.exe",
  "-color",
  "-shellcheck=",
  "-pyflakes=",
  ".github/workflows/ci.yml"
]
``````

UTC start: `2026-12-27T00:55:33.516812+00:00`; exit: **0**

stdout:

``````text

``````

stderr:

``````text

``````

## regression/final_documentation_check.json

``````json
[
  "python",
  "scripts/check_repository.py"
]
``````

UTC start: `2026-12-27T00:57:54.215706+00:00`; exit: **0**

stdout:

``````text
Inspected 210 reviewable repository files (Git ignored caches excluded).
Text/link errors: 0
``````

stderr:

``````text

``````

## regression/git_whitespace_reliable.json

``````json
[
  "git",
  "-c",
  "core.fsmonitor=false",
  "--git-dir=.git",
  "--work-tree=.",
  "--no-optional-locks",
  "diff",
  "--check"
]
``````

UTC start: `2026-12-27T00:55:33.956932+00:00`; exit: **0**

stdout:

``````text

``````

stderr:

``````text

``````

## regression/scope_verification.json

``````json
[
  "python",
  "-c",
  "import ast,hashlib,json,re,subprocess\nfrom pathlib import Path\nr=Path.cwd();base=r/'evidence/phase00/corrections';old=json.loads((r/'evidence/phase00/file_manifest.json').read_text());allowed={'reports/phases/phase_00_report.md','docs/verification/evidence_index.md','docs/environment.md','docs/progress/phase_status.md','docs/decisions/ADR-0002-python-tooling.md'}\nchanged=[]\nfor row in old['files']:\n p=r/row['path'];actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None\n if actual!=row['sha256']:changed.append(row['path'])\nassert set(changed)==allowed,changed\nreceipt=json.loads((base/'history/archive_receipt.json').read_text())\nfor row in receipt['copies']:assert hashlib.sha256((r/row['copy']).read_bytes()).hexdigest()==row['sha256'],row['copy']\noriginal_manifest=next(row for row in json.loads((base/'history/audit/inventory.json').read_text())['files'] if row['path']=='evidence/phase00/file_manifest.json')\nassert hashlib.sha256((r/'evidence/phase00/file_manifest.json').read_bytes()).hexdigest()==original_manifest['sha256']\nfor name,folder in [('main','.venv'),('reproduction','.venv-repro')]:\n cfg=json.loads((base/f'history/audit/{name}-venv-config.json').read_text())['content'];assert (r/folder/'pyvenv.cfg').read_text()==cfg\nfor p in (r/'docs/governance').glob('*.md'):assert p.read_bytes()==(r.parent/'Smart-City-Sensor-Coordinator-Docs'/p.name).read_bytes()\ncanonical=(r/'docs/governance/Smart_City_Master_Prompt_02_Phased_Roadmap.md').read_text();criteria=(r/'docs/acceptance_criteria.md').read_text();extract=lambda text:re.findall(r'^- AC\\d{2}-\\d{2} .+$',text,re.M);assert extract(canonical)==extract(criteria)\nproposal=(r/'docs/research_proposal.md').read_text();assert len(re.findall(r'^\\| DEL-\\d{2} \\|',proposal,re.M))==6\nregistry=(r/'docs/decisions/README.md').read_text();rows=registry.splitlines()\nfor i in range(1,15):assert next(s for s in rows if s.startswith(f'| DEC-{i:02} |')).split('|')[3].strip()=='OPEN'\nassert next(s for s in rows if s.startswith('| DEC-15 |')).split('|')[3].strip().startswith('PROPOSED')\nsource=list((r/'src').rglob('*.py'));tree=ast.parse(source[0].read_text());assert len(source)==1 and len(tree.body)==1 and isinstance(tree.body[0],ast.Expr) and isinstance(tree.body[0].value,ast.Constant) and isinstance(tree.body[0].value.value,str)\ng=['git','-c','core.fsmonitor=false','--git-dir=.git','--work-tree=.','--no-optional-locks']\nhead=subprocess.check_output(g+['rev-parse','HEAD'],text=True).strip();assert head=='ba5c296396b0acf82217fe6dfc6d599972d87469';assert not subprocess.check_output(g+['diff','--cached','--name-only'],text=True).strip()\nfiles={v.decode() for v in subprocess.check_output(g+['ls-files','-co','--exclude-standard','-z']).split(b'\\0') if v};assert not any(any(part.startswith('.venv') or part in {'.cache','__pycache__','.pytest_cache','.ruff_cache','build','dist'} for part in Path(name).parts) for name in files)\npatterns={'private-key':r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----','github-token':r'\\bgh[pousr]_[A-Za-z0-9]{30,}\\b|\\bgithub_pat_[A-Za-z0-9_]{40,}\\b','aws-key':r'\\b(?:AKIA|ASIA)[A-Z0-9]{16}\\b'}\nfindings=[]\nfor name in files:\n text=(r/name).read_text(encoding='utf-8')\n for label,pattern in patterns.items():\n  if re.search(pattern,text):findings.append({'path':name,'pattern':label})\nassert not findings,findings\nplan=json.loads((base/'fresh-environment/plan.json').read_text());target=Path(plan['target'])\nfor path in [str(target/'pyvenv.cfg'),'.venv/pyvenv.cfg','.venv-repro/pyvenv.cfg','.cache/lock-wheels','.env','.env.local']:\n assert subprocess.run(g+['check-ignore','-q','--no-index',path],check=False).returncode==0,path\nprint(json.dumps({'status':'PASS within stated scope','approved_head':head,'only_modified_original_files':changed,'preserved_archive_copies':len(receipt['copies']),'all_original_raw_evidence_unchanged':True,'locks_versions_pyproject_unchanged':True,'research_requirements_RQs_scope_roadmap_risks_unchanged':True,'mandatory_deliverables':6,'all_FSM_decisions_open':True,'source_docstring_only':True,'previous_two_venv_configs_unchanged':True,'candidate_paths_screened':len(files),'ignored_environment_cache_paths_present':False,'credential_shape_matches':findings,'secret_scan_limit':'Bounded patterns plus file review; not exhaustive secrecy proof'},indent=2))"
]
``````

UTC start: `2026-12-27T00:56:10.949669+00:00`; exit: **0**

stdout:

``````text
{
  "status": "PASS within stated scope",
  "approved_head": "ba5c296396b0acf82217fe6dfc6d599972d87469",
  "only_modified_original_files": [
    "docs/decisions/ADR-0002-python-tooling.md",
    "docs/environment.md",
    "docs/progress/phase_status.md",
    "docs/verification/evidence_index.md",
    "reports/phases/phase_00_report.md"
  ],
  "preserved_archive_copies": 60,
  "all_original_raw_evidence_unchanged": true,
  "locks_versions_pyproject_unchanged": true,
  "research_requirements_RQs_scope_roadmap_risks_unchanged": true,
  "mandatory_deliverables": 6,
  "all_FSM_decisions_open": true,
  "source_docstring_only": true,
  "previous_two_venv_configs_unchanged": true,
  "candidate_paths_screened": 207,
  "ignored_environment_cache_paths_present": false,
  "credential_shape_matches": [],
  "secret_scan_limit": "Bounded patterns plus file review; not exhaustive secrecy proof"
}
``````

stderr:

``````text

``````

## regression_run.json

``````json
[
  "<REPOSITORY_ROOT>\\.venv-phase00-c00-02-3fa4e2ced32847a4bb61e793d7afd403\\Scripts\\python.exe",
  "scripts/verify_phase00.py",
  "--output",
  "evidence/phase00/corrections/regression/checks"
]
``````

UTC start: `2026-12-27T00:55:29.146747+00:00`; exit: **0**

stdout:

``````text
<REPOSITORY_ROOT>\evidence\phase00\corrections\regression\checks\pytest.json: exit 0
============================= test session starts =============================
platform win32 -- Python 3.13.16, pytest-9.2.0, pluggy-1.7.0
rootdir: <REPOSITORY_ROOT>
configfile: pyproject.toml
testpaths: tests
collected 1 item

tests\smoke\test_installed_package.py .                                  [100%]

- generated xml file: <REPOSITORY_ROOT>\evidence\phase00\corrections\regression\checks\pytest.xml -
============================== 1 passed in 0.29s ==============================
<REPOSITORY_ROOT>\evidence\phase00\corrections\regression\checks\ruff-lint.json: exit 0
All checks passed!
<REPOSITORY_ROOT>\evidence\phase00\corrections\regression\checks\ruff-format.json: exit 0
34 files already formatted
<REPOSITORY_ROOT>\evidence\phase00\corrections\regression\checks\pip-check.json: exit 0
No broken requirements found.
<REPOSITORY_ROOT>\evidence\phase00\corrections\regression\checks\repository-check.json: exit 0
Inspected 201 reviewable repository files (Git ignored caches excluded).
Text/link errors: 0
<REPOSITORY_ROOT>\evidence\phase00\corrections\regression\checks\git-whitespace.json: exit 0
hint: core.useBuiltinFSMonitor=true is deprecated;please set core.fsmonitor=true instead
hint: Disable this message with "git config advice.useCoreFSMonitorConfig false"
error: daemon terminated
``````

stderr:

``````text

``````

## New read-only explicitly push-filtered connector query

No shell exit code exists for this API call; an empty list is not CI success.

``````json
{
  "correction": "C00-01",
  "user_date": "2026-12-27",
  "user_timezone": "Asia/Tehran",
  "tool": "mcp__codex_apps__github_fetch_commit_workflow_runs",
  "request": {
    "repo_full_name": "BrilliantPhoenix2024/Smart-City-Sensor-Coordinator",
    "commit_sha": "ba5c296396b0acf82217fe6dfc6d599972d87469",
    "event": "push"
  },
  "started_utc": "2026-12-27 00:50:39 UTC",
  "completed_utc": "2026-12-27 00:50:40 UTC",
  "response": {
    "content": [
      {
        "type": "text",
        "text": "Action completed."
      }
    ],
    "structuredContent": {
      "workflow_runs": []
    },
    "isError": false
  },
  "error": false,
  "limitations": [
    "Read-only connector result; no shell exit code exists for this API call.",
    "At most 100 returned runs for this commit and explicit push event; does not cover every event or prove absence of all historical runs.",
    "Empty results are not a successful hosted CI execution.",
    "The candidate remains uncommitted; the baseline query does not validate the candidate workflow."
  ]
}
``````
