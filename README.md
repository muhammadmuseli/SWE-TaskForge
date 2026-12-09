# SWE TaskForge

A local, AI-assisted Python learning project for software engineering task design, deterministic solution verification, evaluation report comparison, and static code analysis.

## Motivation

Aggregate model scores can hide individual improvements and regressions. SWE TaskForge brings together several complementary workflows for inspecting evaluation outcomes, documenting coding tasks, and checking reference and candidate implementations against explicit tests.

## Features

| Workspace | Function |
| --- | --- |
| Report comparison | Compare shared tasks in two SWE-bench schema-v2 JSON reports, identify improvements and regressions, filter outcomes, and export JSON or CSV. |
| Task design | Document a repository, pinned commit, problem, expected behavior, acceptance criteria, test command, and fail-to-pass/pass-to-pass test identifiers; validate specification completeness and export JSON. |
| Verification lab | Run deterministic checks on bundled baseline, reference, and candidate implementations; display code diffs and per-test outcomes. |
| History | Save comparison and verification results locally in SQLite and export the history as JSON. |
| Repository workspace | Navigate to public GitHub repositories, issues, pull requests, and commit history using links. |
| Code analyzer | Inspect Python source without executing it; report syntax and indentation errors, possible undefined global names, and bare `except` warnings with line numbers, source excerpts, and suggested actions in English, German, or Arabic. |

## Quick start

Use Python 3.10 or later (Python 3.12 is configured in CI). From the extracted project directory:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address=127.0.0.1
```

Open http://localhost:8501 in your browser. The Windows launcher is optional; use the command above if it does not start.

## Example: solution verification

The verification lab contains three synthetic learning tasks: `discount`, `pagination`, and `password_validation`.

```bash
python verifier.py password_validation
```

The password validation exercise illustrates the difference between fixing a targeted defect and preserving existing behavior. Its reference implementation passes all six checks; the deliberately incomplete candidate is rejected. It is an educational example, not a production password policy.

- **Fail-to-pass:** a targeted check must fail on the baseline and pass on the reference solution.
- **Pass-to-pass:** an existing behavior must remain correct on the baseline and reference solution.
- A candidate is accepted only when the baseline and reference satisfy the task requirements and all candidate checks pass.

## Example: report comparison

```bash
python compare.py examples/baseline.json examples/candidate.json
```

The bundled synthetic reports produce two comparable tasks, one improvement, one regression, and one excluded uncertain task. Both resolution rates are 50%. The rates describe the comparable shared cohort, not official benchmark scores. Real reports must use matching dataset versions and evaluation settings; the tool cannot verify those assumptions.

## Architecture

```text
app.py             # Streamlit dashboard
compare.py         # Report parsing and comparison
task_design.py    # Task specification checks
verifier.py        # Trusted bundled task execution
history.py         # SQLite persistence
analyzer.py        # Static Python source inspection
lab/               # Synthetic tasks and checks
examples/          # Synthetic reports
tests/            # Automated tests
.github/workflows/ # CI configuration
Dockerfile         # Optional application container
```

The dashboard calls these modules directly. Exported task specifications are not automatically executed by the verification lab.

## Testing

```bash
python -m unittest discover -s tests -v
```

Preparation-environment result: 24 tests discovered, 23 passed, one dashboard test skipped because Streamlit was unavailable. CI is configured for Windows and Linux; successful remote CI runs have not been verified. The optional Docker configuration has not been runtime-tested.

## Scope and limitations

- This is an independent learning application inspired by SWE-bench, not the upstream benchmark or an official integration. The upstream harness is not included.
- Real SWE-bench report compatibility has not been validated end to end. Bundled reports and coding tasks are synthetic, not actual model predictions.
- The task designer checks specifications, not their semantic correctness or solvability.
- The verifier executes trusted bundled examples only, not uploaded code or external repositories. Docker is for application deployment, not a sandbox for untrusted code.
- Static analysis uses Python compilation, AST and symbol-table heuristics, not an external LLM. Warnings can be incomplete or incorrect; absence of findings does not prove correctness.
- GitHub workspace provides navigation links only. It does not use the GitHub API.
- History is local; do not publish private evaluation data, credentials, or client materials.

## Development and attribution

Developed as an AI-assisted portfolio learning project with Muhammad Museli's direction and local testing. ChatGPT helped generate the initial implementation, subsequent features, and fixes. Muhammad added and tested the password-validation exercise with guidance, reproduced a Windows SQLite file-lock error, and proposed multilingual code diagnostics. The V5 package reconstructs the password-validation exercise from the earlier shared implementation and reported results.

Inspired by [SWE-bench](https://github.com/SWE-bench/SWE-bench) and its report format (commit `02e7a74ffd0b707aab73d203fe87bdc7c76afc8e`). No upstream source code is bundled, and no upstream endorsement is claimed.
