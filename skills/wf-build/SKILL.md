---
name: wf-build
description: >-
  Execute atomic tasks from 04-tasks.md using TDD, stack-specific guardrails, and optional parallel delegation to specialized be/fe subagents while tracking task completion. Use when implementing code via /wf-build.
---

# Workflow Stage 5: Build (`/wf-build`)

Implement the planned tasks in `docs/workflows/<slug>/04-tasks.md` cleanly, wave by wave, following TDD and auto-detected stack conventions.

## Steps

1. **Check Prerequisites & Load Tasks (Soft-Gate)**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py check <slug> build
     ```
   - Read `docs/workflows/<slug>/index.md`, `03-architecture.md`, `04-tasks.md`, and inspect `mockup/index.html` if UI tasks exist.
   - Enforce the **Consistency Guard**: if any implementation discovery conflicts with `D-*`, `FR-*`, or `BR-*`, stop and ask **Persist** vs **Change Spec** before writing code.

2. **Apply Auto-Detected Stack Adapters**:
   - **Non-Avantrade React**: read `/home/jepoy/.gemini/REACT_COMPONENT_SOP.md` before editing any `.jsx`/`.tsx` component or token.
   - **`OJT_AVANTRADE` / Spring Boot**: follow `/home/jepoy/Documents/MEMORY` and `springboot-codebase-aligner` conventions.
   - **Other stacks**: follow native repo patterns documented in `03-architecture.md`.

3. **Execute Wave by Wave (TDD + Parallel Delegation)**:
   - Execute tasks in wave order (`Wave 1`, `Wave 2`, ...).
   - When a wave has independent `be` and `fe` tasks touching disjoint files, delegate concurrently via `invoke_subagent` (`TypeName: "be"` and `TypeName: "fe"`, passing exact contracts, file ownership, and verification commands). For single-layer or small repos, implement directly.
   - For every task: write/update tests first (red-green-refactor), run its micro-verification command, and check off `- [x] \`T-XX\`` in `04-tasks.md`.

4. **Index & Handoff**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> build done
     ```
   - Report completed tasks (`T_done/T`), modified files, and micro-test results, then recommend **`/wf-verify <slug>`**.
