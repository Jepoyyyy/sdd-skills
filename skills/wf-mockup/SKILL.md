---
name: wf-mockup
description: >-
  Generate an interactive HTML/CSS/JS browser mockup from architecture and spec documents to validate screens, user flows, and UI states before task breakdown or coding. Use when the user answers yes to generating a mockup after /wf-architect or invokes /wf-mockup standalone.
---

# Workflow Stage 3b (Optional): Interactive Mockup (`/wf-mockup`)

Create a clickable, self-contained interactive HTML mockup under `docs/workflows/<slug>/mockup/` so UI flows, layout hierarchy, and component states are validated before breaking down build tasks.

## Steps

1. **Check Prerequisites & Load UI Spec (Soft-Gate)**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py check <slug> mockup
     ```
   - Read `docs/workflows/<slug>/index.md`, `02-spec.md` (`BF-*`, `FR-*`), and the UI/Component section of `03-architecture.md`.
   - Enforce the **Consistency Guard** if any requested visual behavior contradicts `D-*` or `BR-*`.

2. **Design & Build Interactive HTML Mockup**:
   - Create `docs/workflows/<slug>/mockup/index.html` (plus clean local CSS/JS if multi-screen) with zero build step required.
   - Cover every primary screen/flow from `BF-*` with interactive navigation between views.
   - Include a lightweight state switcher bar so the user can preview all 4 states (`default`, `loading`, `empty`, `error`, plus `disabled` controls).
   - Reflect semantic design tokens/palette from `03-architecture.md` (and `REACT_COMPONENT_SOP.md` tokens if applicable).

3. **Present & Iterate**:
   - Provide the clickable path to `docs/workflows/<slug>/mockup/index.html` (and preview in browser if requested).
   - Collect feedback and refine the mockup until approved; if feedback changes requirements, run the **Consistency Guard** (`Persist` vs `Change Spec`).

4. **Index & Handoff**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> mockup done
     ```
   - Update the `Mockup Decision` line in `03-architecture.md` to reference `./mockup/index.html`, then recommend **`/wf-project-task <slug>`**.
