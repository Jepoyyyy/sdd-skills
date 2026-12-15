---
name: wf-architect
description: >-
  Design the Technical Specification Document (TSD) and stack-agnostic architecture — covering system diagrams, data schemas, API/UI contracts, security, error handling, NFRs, and codebase conventions — then always ask whether to generate a mockup before task breakdown. Use when creating a TSD or designing system architecture via /wf-architect.
---

# Workflow Stage 3: Architect & TSD (`/wf-architect`)

Produce the indexed Technical Specification Document (TSD) and conventions (`docs/workflows/<slug>/03-architecture.md`) aligned with the repository stack, without jumping into implementation or micro-task breakdown.

## Steps

1. **Check Prerequisites & Load Context (Soft-Gate)**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py check <slug> architect
     ```
   - Read `docs/workflows/<slug>/index.md`, `02-spec.md`, and relevant `D-*` items. Enforce the **Consistency Guard** on any conflicting requirements.

2. **Audit Stack & Auto-Detect Adapters**:
   - Inspect repo manifests, folder structure, and conventions (use `graphify-out/` if present).
   - Apply stack adapters **only when relevant**:
     - Spring Boot / `OJT_AVANTRADE`: read `/home/jepoy/Documents/MEMORY/_index.md` and align with `springboot-codebase-aligner`.
     - Non-Avantrade React: read `/home/jepoy/.gemini/REACT_COMPONENT_SOP.md` and audit existing UI components/tokens.
     - Other stacks (Go, Python, Laravel, Node, CLI, etc.): follow native repo conventions.

3. **Propose Approaches & Finalize TSD (`03-architecture.md`)**:
   - Present 2–3 architectural options with trade-offs and a clear recommendation (apply YAGNI).
   - Once approved, write `docs/workflows/<slug>/03-architecture.md` using `/home/jepoy/.gemini/config/plugins/wf-pipeline/references/templates/03-architecture.md`:
     - Populate the top **TSD Index (`TS-01..`)** linked to `FR-*`/`BR-*`/`D-*`.
     - Cover system diagram, stack conventions, DB schema/migrations, API/interface contracts, auth/security & error matrix, NFR/observability, UI/component strategy (if UI exists), and verification commands.
   - Do **not** write micro-task checklists here — leave task decomposition to `/wf-project-task`.

4. **Index & Mandatory Mockup Gate**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> architect done
     ```
   - **ALWAYS ask at the end of `/wf-architect`**:
     - If the project has UI: *"TSD & arsitektur sudah selesai di `03-architecture.md`. **Apakah kamu mau generate mockup-nya dulu?** (Ya → lanjut ke `/wf-mockup <slug>` | Tidak → langsung ke `/wf-project-task <slug>`)"*
     - If strictly non-UI (API/CLI/library): *"Proyek ini non-UI — lewati mockup dan langsung lanjut ke `/wf-project-task <slug>`, atau tetap ingin mockup visual?"*
