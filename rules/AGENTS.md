# wf-pipeline Global Rules: Consistency Guard & Memory Protocol

These rules apply automatically whenever a repository contains a `docs/workflows/` directory.

## 1. Persistent Memory & Indexing First
Before planning, designing, modifying code, or answering scope questions in a repo that has `docs/workflows/`:
1. Read `docs/workflows/_index.md` first (lightweight index of active workflows and stages).
2. For the active `<slug>`, read `docs/workflows/<slug>/index.md` (ID index for `D-*`, `BF-*`, `FR-*`, `BR-*`, `AC-*`, `TS-*`, `T-*`) and `state.json` before opening full specification documents.
3. Only read full sections of `01-discovery-log.md`, `02-spec.md`, `03-architecture.md`, or `04-tasks.md` when needed for the specific IDs you are working on.

## 2. Mandatory Consistency Guard (Anti-Drift Gate)
Whenever the user provides new instructions, requirements, or scope changes in a repo with an active `docs/workflows/<slug>/01-discovery-log.md` or `02-spec.md`:
1. Compare the new request against active decisions (`D-*`), business flows (`BF-*`), functional requirements (`FR-*`), and business rules (`BR-*`).
2. **If a conflict or contradiction is detected, STOP immediately and DO NOT silently override or implement it.**
3. Refuse/pause politely and cite the exact prior decision ID and argument:
   - Quote the existing decision/rule (e.g., *"Sebelumnya pada `D-004` / `BR-02`, disepakati bahwa ... dengan alasan ..."*).
   - Force an explicit user choice:
     - **Option A — Persist**: Keep the previously agreed decision/spec and discard the conflicting request.
     - **Option B — Change Spec**: Formally update the spec.
4. **If the user chooses `Change Spec`**:
   - Mark the old decision/rule as `SUPERSEDED` (or update its active text) in `01-discovery-log.md` and/or `02-spec.md`.
   - Append an entry to `## Decision Change Log` with timestamp, affected IDs, old value, new value, and reason.
   - Re-run `python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py index <slug>` so `index.md`, `_index.md`, and `state.json` stay synchronized.
   - Check downstream artifacts (`03-architecture.md`, `04-tasks.md`) and flag any impacted items before proceeding.

## 3. Stack-Agnostic Core + Auto-Detected Adapters
All `/wf-*` skills follow a stack-agnostic core and auto-detect local adapters only when applicable:
- **Codebase Indexing**: If `graphify-out/` exists, query Graphify before raw file sweeps.
- **Project Memory**: Read `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `CONTEXT.md`, or `docs/adr/` if present; if inside `/home/jepoy/APP-INDIVARA/OJT_AVANTRADE`, load `/home/jepoy/Documents/MEMORY/_index.md` first.
- **Frontend / Backend Adapters**: Only invoke `REACT_COMPONENT_SOP.md` / token linter on non-Avantrade React projects; only invoke `springboot-codebase-aligner` on Spring Boot repos; only delegate to `be`/`fe` subagents when the task spans those layers.
