---
name: wf-verify
description: >-
  Run end-to-end quality gates (tests, build, lint/typecheck, stack-specific validators, Playwright, SonarQube) and verify every Acceptance Criterion (AC-*) to produce 05-verify-report.md. Use when verifying implementation quality via /wf-verify.
---

# Workflow Stage 6: Verify (`/wf-verify`)

Produce objective verification evidence (`docs/workflows/<slug>/05-verify-report.md`) proving all automated checks pass and every `AC-*` in `02-spec.md` is satisfied.

## Steps

1. **Check Prerequisites & Load Criteria (Soft-Gate)**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py check <slug> verify
     ```
   - Read `docs/workflows/<slug>/index.md`, `02-spec.md` (`AC-*`), and `03-architecture.md` (Verification Strategy).

2. **Run Auto-Detected Verification Suite (Graceful Fallback)**:
   Run every check applicable to the repo; mark inapplicable tools as `SKIP` (never fabricate results):
   - **Unit & Integration Tests**: run the project's test command (e.g., `npm test`, `mvn test`, `pytest`, `go test ./...`, `php artisan test`).
   - **Build**: verify production build compiles cleanly.
   - **Lint & Typecheck**: e.g., `npm run lint`, `npx tsc --noEmit`, `ruff`/`mypy`, `golangci-lint`.
   - **React Non-Avantrade Mandatory Gate** *(only if non-Avantrade React)*:
     - `node /home/jepoy/.gemini/config/plugins/ui-ux-pro-max/.claude/skills/design-system/scripts/validate-tokens.cjs --dir src/`
     - `! grep -rnE "axios\.|fetch\(|useMutation\(" src/components/ui/ src/components/shared/ 2>/dev/null`
   - **Playwright E2E** *(if `playwright.config.*` exists)*: run Playwright tests / browser verification.
   - **SonarQube** *(if `sonar-project.properties` exists)*: run Sonar analysis / quality gate check.

3. **Audit Acceptance Criteria Traceability**:
   - Map every active `AC-01..` from `02-spec.md` to concrete test output or live verification evidence (`PASS` or `FAIL`).
   - If any check or `AC-*` fails, list exact reproduction & fix pointers under **Blocking Issues** (do not mark overall gate `PASS`).

4. **Write Report, Index & Handoff**:
   - Save `docs/workflows/<slug>/05-verify-report.md` using `/home/jepoy/.gemini/config/plugins/wf-pipeline/references/templates/05-verify-report.md`.
   - If `Overall Gate == PASS`, run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> verify done
     ```
   - Recommend **`/wf-ship <slug>`** when `PASS`, or **`/wf-build <slug>`** to fix blockers when `FAIL`.
