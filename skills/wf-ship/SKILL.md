---
name: wf-ship
description: >-
  Run final code review (CodeRabbit or structured review), update documentation and changelog, draft a clean PR description, and generate 06-ship-summary.md. Use when preparing verified work for review, merge, or release via /wf-ship.
---

# Workflow Stage 7: Ship (`/wf-ship`)

Finalize code review, documentation, and PR/release handoff into `docs/workflows/<slug>/06-ship-summary.md` after verification passes.

## Steps

1. **Check Prerequisites & Git State (Soft-Gate)**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py check <slug> ship
     ```
   - Read `docs/workflows/<slug>/index.md` and `05-verify-report.md`. If `Overall Gate` is `FAIL`, warn the user before proceeding.
   - Inspect `git status` and `git diff --stat` (or diff against base branch).

2. **Run Code Review**:
   - If CodeRabbit / `code-review` skill is available and changes exist in git, run a focused code review against both coding standards and `02-spec.md` (`FR-*`, `BR-*`).
   - Resolve critical/high findings (and re-run affected tests) before drafting the PR.

3. **Update Docs & Changelog**:
   - Update `README.md`, API docs, or `CHANGELOG.md` only where behavior, configuration, or public contracts changed.

4. **Draft PR & Write Ship Summary**:
   - Save `docs/workflows/<slug>/06-ship-summary.md` using `/home/jepoy/.gemini/config/plugins/wf-pipeline/references/templates/06-ship-summary.md` (including PR title, concise summary, spec coverage `FR-*`/`AC-*`, and test plan).
   - Never force-push or merge to `main`/`master` without explicit user confirmation.

5. **Index & Complete**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> ship done
     ```
   - Present the PR draft and ship summary to the user.
