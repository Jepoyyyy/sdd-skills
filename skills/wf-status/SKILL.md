---
name: wf-status
description: >-
  Scan all active workflows in docs/workflows/, display stage progress, traceability counts, and gaps, and recommend the exact next /wf-* slash command. Use when resuming work in a new session or checking workflow progress via /wf-status.
---

# Workflow Dashboard (`/wf-status`)

Inspect the state of all workflows in the current repository and surface the exact next step without reading full specification documents.

## Steps

1. **Run Status Scanner**:
   ```bash
   python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py status
   ```

2. **Inspect Specific Workflow (Optional)**:
   - If the user passed a `<slug>` (or only one workflow is active), also run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py index <slug>
     ```
   - Read `docs/workflows/<slug>/index.md` to surface:
     - Current stage & completed stages (`done` / `pending` / `skipped`)
     - Counts of `D-*`, `BF-*`, `FR-*`, `BR-*`, `AC-*`, `TS-*`, and `T_done/T`
     - Any **Traceability Gaps** (unmapped `FR-*` or `AC-*`).

3. **Recommend Next Action**:
   - Present a concise status table and explicitly recommend the exact next slash command (e.g., `/wf-business-flow <slug>`, `/wf-project-task <slug>`, or `/wf-build <slug>`).
