# Discovery Knowledge Coverage Checklist

These are the root branches of the discovery design tree. Copy the rows you need into the `## Knowledge Coverage` table of `01-discovery-log.md`.

**Status values**
- `OPEN`: not yet fully grilled.
- `RESOLVED`: specific and verifiable, with no ambiguity triggers left.
- `N/A`: the user explicitly confirmed this dimension does not apply. You may suggest `N/A`, but never assume it.

## Core Dimensions (always required)

| ID | Dimension | Resolved means you can state… |
|---|---|---|
| `K-01` | Problem & Motivation | The concrete pain, who has it, why now, and what happens if nothing is built |
| `K-02` | Actors & Roles | Every actor/role, what each one may or may not do, and the auth/identity model |
| `K-03` | Core Capabilities | The full list of capabilities with no "dll/etc", each traceable to an actor |
| `K-04` | Primary User Journeys | Trigger → steps → end state for every main journey |
| `K-05` | Data & Entities | Key entities, their important fields, ownership, lifecycle, and retention |
| `K-06` | Business Rules & Validations | Invariants, limits, calculations, and state rules, stated with numbers |
| `K-07` | Edge Cases & Failure Modes | What happens on invalid input, duplicates, timeouts, partial failures, and concurrency |
| `K-08` | Integrations & External Systems | Every third-party service/API/system, its direction, and the ownership of credentials |
| `K-09` | Constraints & NFRs | Platform, stack constraints, performance numbers, security/compliance, budget, and deadline |
| `K-10` | Scope & Non-Goals | Explicit MVP boundary, what is deferred, and what will never be built |
| `K-11` | Success Criteria & Metrics | Measurable signals that the result works, plus the kill criterion |
| `K-12` | Release & Operations | Environments, deployment target, rollout, data migration, and who operates it |

## Brownfield-Only Dimensions (add when `mode = brownfield`)

| ID | Dimension | Resolved means you can state… |
|---|---|---|
| `K-13` | Existing Behaviour & Impact | Which existing modules/flows change, and what must keep working unchanged |
| `K-14` | Conventions & Constraints in Repo | Patterns to follow, things that must not be touched, and backward-compatibility rules |

> Explore first: for `K-13`/`K-14`, read the code, project memory, and Graphify before asking. Ask the user only to confirm findings or to supply intent.

## Example Table (in `01-discovery-log.md`)

```markdown
## Knowledge Coverage

| ID | Dimension | Status | Decisions |
|---|---|---|---|
| `K-01` | Problem & Motivation | `RESOLVED` | `D-001`, `D-002` |
| `K-02` | Actors & Roles | `OPEN` | `D-003` |
| `K-08` | Integrations & External Systems | `N/A` | `D-009` (user confirmed: no integrations in MVP) |
```
