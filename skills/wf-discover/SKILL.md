---
name: wf-discover
description: >-
  Gather project context, auto-detect greenfield or brownfield mode, relentlessly grill the user until requirements are specific, and persist a structured Q&A Decision Log. Use when starting a new product, feature, or workflow via /wf-discover or when requirements need deep discovery before specification.
---

# Workflow Stage 1: Discover (`/wf-discover`)

Gather facts from the environment, grill the user until zero ambiguity remains, and persist all locked decisions into `docs/workflows/<slug>/01-discovery-log.md`.

## Steps

1. **Initialize & Auto-Detect Mode**:
   - Derive a short kebab-case `<slug>` from the request (or ask if unclear).
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py init <slug>
     ```
   - Inspect the detected `mode` (`greenfield` vs `brownfield`) and `detected_stack`.

2. **Gather Facts Before Asking** *(brownfield adapter)*:
   - Never ask the user facts you can look up in the repo.
   - If `graphify-out/` exists, query Graphify first for architecture/file relationships.
   - Read `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `CONTEXT.md`, `README.md`, or `docs/adr/` if present.
   - If inside `/home/jepoy/APP-INDIVARA/OJT_AVANTRADE`, read `/home/jepoy/Documents/MEMORY/_index.md` first.

3. **Relentless Grilling**:
   - Interview the user depth-first (one focused frontier question at a time, always with a recommended answer and brief rationale).
   - Resolve: problem statement, target actors, core capabilities, in-scope vs out-of-scope (non-goals), constraints, edge cases, and success criteria.
   - If an existing `01-discovery-log.md` already exists for `<slug>`, enforce the **Consistency Guard** (`Persist` vs `Change Spec`).

4. **Write Persistent Discovery Log**:
   - Follow `/home/jepoy/.gemini/config/plugins/wf-pipeline/references/templates/01-discovery-log.md`.
   - Assign sequential Decision IDs (`D-001`, `D-002`, ...) in the top **Decision Index** table AND record the exact Q&A + agreed rationale in the transcript.
   - Save to `docs/workflows/<slug>/01-discovery-log.md`.

5. **Index & Handoff**:
   - Run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> discover done
     ```
   - Present a concise summary of locked decisions (`D-001`..`D-NNN`), ask the user to confirm, and recommend proceeding to **`/wf-business-flow <slug>`**.
