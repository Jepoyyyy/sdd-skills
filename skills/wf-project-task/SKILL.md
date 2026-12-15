---
name: wf-project-task
description: >-
  Break finalized architecture, conventions, spec requirements, and optional mockup into small, atomic, verifiable implementation tasks (04-tasks.md) with dependency waves and full FR/AC traceability. Use when decomposing work before coding via /wf-project-task.
---

# Workflow Stage 4: Project Task Breakdown (`/wf-project-task`)

Convert `02-spec.md`, `03-architecture.md`, repo conventions, and `mockup/` (if present) into small, specific, single-responsibility tasks in `docs/workflows/<slug>/04-tasks.md` so `/wf-build` executes with precision.

## Steps

1. **Check Prerequisites & Load Traceability Index (Soft-Gate)**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py check <slug> project-task
     ```
   - Read `docs/workflows/<slug>/index.md`, `02-spec.md`, `03-architecture.md`, and check if `docs/workflows/<slug>/mockup/` exists.
   - Enforce the **Consistency Guard** against `D-*` and `BR-*`.

2. **Decompose Into Small, Specific Tasks**:
   - Follow `/home/jepoy/.gemini/config/plugins/wf-pipeline/references/templates/04-tasks.md`.
   - Each task (`T-01`, `T-02`, ...) MUST specify:
     - Checkbox `- [ ] \`T-XX\`: <imperative title>`
     - Layer tag (`layer: be`, `fe`, or `core` — adapt to the repo's actual stack)
     - Explicit Spec Refs (`refs: FR-XX, AC-XX, BR-XX`)
     - Exact target files & test files
     - Dependencies (`Depends On: none | T-XX`)
     - Concrete convention reminders (e.g., token rules, response wrappers, migration naming)
     - Exact micro-verification command
   - Group independent tasks into **Parallelization Waves** (`Wave 1`, `Wave 2`, ...) so `/wf-build` knows what can safely run concurrently without file conflicts.

3. **Save, Index & Check Coverage Gaps**:
   - Save to `docs/workflows/<slug>/04-tasks.md`.
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> project-task done
     ```
   - Inspect the `GAPS:` output from `wf_cli.py`. If any active `FR-*` or `AC-*` is unreferenced, add or map a task before finishing so traceability coverage is 100%.

4. **Handoff**:
   - Summarize total tasks, waves, and zero-gap status; ask user approval before recommending **`/wf-build <slug>`**.
