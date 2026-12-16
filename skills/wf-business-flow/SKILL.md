---
name: wf-business-flow
description: >-
  Grill business workflows, actors, edge cases, and final application outcomes to produce an indexed Functional Specification Document (02-spec.md) with Mermaid business flows. Use when finalizing business flows or FSD via /wf-business-flow after discovery or standalone.
---

# Workflow Stage 2: Business Flow & FSD (`/wf-business-flow`)

Transform discovery decisions into a finalized, ID-indexed Functional Specification Document (`docs/workflows/<slug>/02-spec.md`) with clear business flows and verifiable acceptance criteria.

## Steps

1. **Check Prerequisites & Load Index (Soft-Gate)**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py check <slug> business-flow
     ```
   - Read `docs/workflows/<slug>/index.md` and `01-discovery-log.md` (if present). If running standalone without discovery, initialize `<slug>` first via `wf_cli.py init <slug>` and note missing discovery decisions.
   - If the check reports `discovery grilling: INCOMPLETE`, warn the user and recommend resuming `/wf-discover <slug>` for the open `K-*` rows before locking the FSD. Continue only on explicit user approval.

2. **Enforce Consistency Guard**:
   - Validate every business flow input against active `D-*` decisions in `01-discovery-log.md`.
   - On any conflict, stop, cite the exact `D-*` ID and prior argument, and require the user to choose **Persist** or **Change Spec** (logging changes to `## Decision Change Log`).

3. **Grill Business Flows to Completion**:
   - Ask focused questions with recommended answers to settle:
     - Actors, roles, and permissions.
     - Happy path step-by-step from trigger to final persisted/visible outcome.
     - State transitions, validations, failure/retry/rollback paths, and edge cases.
     - Concrete acceptance criteria (Given / When / Then).

4. **Finalize Indexed FSD (`02-spec.md`)**:
   - Follow `/home/jepoy/.gemini/config/plugins/wf-pipeline/references/templates/02-spec.md`.
   - Populate the top **Spec Index** with unique IDs:
     - `BF-01..` (Business Flows + Mermaid `flowchart TD` / `sequenceDiagram`)
     - `FR-01..` (Functional Requirements linked to `D-*` & `BF-*`)
     - `BR-01..` (Business Rules & invariants)
     - `AC-01..` (Verifiable Acceptance Criteria)
   - Save to `docs/workflows/<slug>/02-spec.md`.

5. **Index Spec & Handoff**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> business-flow done
     ```
   - Report the indexed counts (`BF`, `FR`, `BR`, `AC`), confirm user sign-off on `02-spec.md`, and recommend **`/wf-architect <slug>`**.
