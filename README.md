# sdd-skills

Modular Spec-Driven Development (SDD) workflow plugin (`wf-pipeline`) for Antigravity — 9 standalone yet end-to-end connected `/wf-*` skills with persistent decision memory, spec & TSD traceability indexing, and a global Consistency Guard.

## Pipeline Overview

```text
/wf-discover -> /wf-business-flow -> /wf-architect -> [/wf-mockup] -> /wf-project-task -> /wf-build -> /wf-verify -> /wf-ship
                                                                                                         (+ /wf-status)
```

| Stage | Slash Command | Purpose | Handoff Artifact |
|---|---|---|---|
| 1 | `/wf-discover` | Auto-detect greenfield/brownfield, relentless grilling, persistent Q&A log | `01-discovery-log.md` (`D-*`) |
| 2 | `/wf-business-flow` | Grill business flows & finalize indexed FSD with Mermaid diagrams | `02-spec.md` (`BF-*`, `FR-*`, `BR-*`, `AC-*`) |
| 3 | `/wf-architect` | Produce indexed TSD, contracts & conventions + mandatory mockup prompt | `03-architecture.md` (`TS-*`) |
| 3b | `/wf-mockup` | *(Optional)* Interactive HTML/CSS/JS browser mockup with 4-state switcher | `mockup/index.html` |
| 4 | `/wf-project-task` | Break conventions & TSD into small atomic tasks + parallel waves | `04-tasks.md` (`T-*`) |
| 5 | `/wf-build` | Execute wave-by-wave with TDD & auto-detected stack adapters | Code & unit tests |
| 6 | `/wf-verify` | Quality gates (tests, build, lint, Playwright, SonarQube) + AC audit | `05-verify-report.md` |
| 7 | `/wf-ship` | Code review, docs/changelog updates, PR draft | `06-ship-summary.md` |
| - | `/wf-status` | Dashboard of all active workflows in `docs/workflows/` | `_index.md` / `index.md` |

## Key Features

- **Grill-me Discovery Engine**: `/wf-discover` replicates [Matt Pocock's grill-me](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) (one forcing question per turn, recommended answers, explore before asking, depth-first design tree). It adds Knowledge Coverage dimensions (`K-*`), ambiguity triggers, an incremental `DRAFT` log, and a hard exit gate enforced by `wf_cli.py`. See `references/discovery-grill-protocol.md`.

- **Global Consistency Guard (`rules/AGENTS.md`)**: Detects conflicts against active `D-*`, `BF-*`, `FR-*`, and `BR-*` decisions and requires an explicit **Persist** vs **Change Spec** choice (logged to `## Decision Change Log`).
- **3-Layer Memory & Traceability Indexing (`scripts/wf_cli.py`)**: Maintains `docs/workflows/_index.md`, `docs/workflows/<slug>/index.md`, and `state.json`, tracking `D-* -> BF-*/FR-*/BR-*/AC-* -> TS-* -> T-*` and flagging traceability gaps.
- **Stack-Agnostic Core + Auto-Detected Adapters**: Works for any software project (web, API, CLI, mobile, greenfield, or brownfield).

## Installation

Place this repository under `~/.gemini/config/plugins/wf-pipeline/` (or register via `plugins.json`).
