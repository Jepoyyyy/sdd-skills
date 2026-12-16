---
name: wf-discover
description: >-
  Gather project context, auto-detect greenfield or brownfield mode, and relentlessly grill the user (Matt Pocock grill-me discipline) across every knowledge dimension until no ambiguity remains, persisting a structured Q&A Decision Log. Use when starting a new product, feature, or workflow via /wf-discover or when requirements need deep discovery before specification.
---

# Workflow Stage 1: Discover (`/wf-discover`)

Interview the user relentlessly about every aspect of the idea until you reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one by one. Persist everything into `docs/workflows/<slug>/01-discovery-log.md`.

**Required reading before the first question:**
- [discovery-grill-protocol.md](../../references/discovery-grill-protocol.md): rules, question format, ambiguity triggers, stop conditions.
- [discovery-checklist.md](../../references/discovery-checklist.md): the knowledge dimensions `K-*` that act as the roots of the design tree.

## Steps

1. **Initialize or Resume**:
   - Derive a short kebab-case `<slug>` (ask if unclear), then run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py init <slug>
     ```
   - If `01-discovery-log.md` already exists, read `index.md` and **resume from the open `K-*` frontier**. Never re-ask resolved branches. Enforce the **Consistency Guard** on conflicts.

2. **Explore Before Asking** (never ask what you can look up):
   - Brownfield: query `graphify-out/` first if present, then read `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `CONTEXT.md`, `README.md`, and `docs/adr/`.
   - Inside `/home/jepoy/APP-INDIVARA/OJT_AVANTRADE`: read `/home/jepoy/Documents/MEMORY/_index.md` first.
   - Turn findings into "I found X, is this still correct?" confirmations.

3. **Create the DRAFT Log Immediately**:
   - Copy `/home/jepoy/.gemini/config/plugins/wf-pipeline/references/templates/01-discovery-log.md`, set `**Status**: DRAFT`, and fill the `## Knowledge Coverage` table with `K-01..K-12`. Add `K-13`/`K-14` when the mode is brownfield. Every row starts as `OPEN`.

4. **Grill Loop** (repeat until the stop conditions hold):
   - Ask **exactly one** forcing question per turn, in the protocol format, always with a recommended answer and rationale.
   - After **every** answer: record a `D-*` row and the Q&A in the DRAFT log, derive new follow-up branches, run the **Ambiguity Triggers** check, update the `K-*` status, then pick the next frontier question depth-first.
   - Vague, deferred, hedged, or "dll/etc" answers are never final. Re-grill them with a narrower forcing question.
   - "Terserah" is accepted only after the user explicitly says "ya" to your concrete recommendation.

5. **Hard Exit Gate** (all must be true; there is no question-count limit):
   - Every `K-*` row is `RESOLVED` or user-confirmed `N/A`.
   - The last 3 answers created no new branches.
   - A final Ambiguity Sweep over the log finds nothing.
   - The user explicitly confirms the **Shared Understanding Summary** (problem, actors, scope and non-goals, plus all `D-*` grouped by `K-*`).
   - If the user stops early ("lanjut nanti"), keep `DRAFT`, keep open rows `OPEN`, save, and end without finalizing.

6. **Lock In & Handoff**:
   - Set `**Status**: FINAL`, then run:
     ```bash
     python3 /home/jepoy/.gemini/config/plugins/wf-pipeline/scripts/wf_cli.py set-stage <slug> discover done
     ```
   - The CLI **refuses** (exit 2) while any `K-*` row is open or the status is not `FINAL`. If that happens, go back to the Grill Loop.
   - Recommend **`/wf-business-flow <slug>`**.
