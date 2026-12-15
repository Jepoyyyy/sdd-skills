# Technical Specification Document (TSD) & Architecture: `<slug>`

- **Version**: `1.0`
- **Based On**: [01-discovery-log.md](./01-discovery-log.md), [02-spec.md](./02-spec.md)
- **Has UI**: `<yes | no>`

## TSD Index (`TS-*`)

| ID | Technical Component / Decision | Layer | Status | Refs |
|---|---|---|---|---|
| `TS-01` | <Core architecture / service / schema design> | `be\|fe\|core` | `ACTIVE` | `FR-01`, `D-001` |

## 1. Architecture Approach, Trade-offs & System Diagram
- **Chosen Approach**: <Summary>
- **Why**: <Trade-off rationale & YAGNI justification>

```mermaid
flowchart LR
    Client --> API --> Service --> DB[(Database)]
```

## 2. Stack & Codebase Conventions
- **Stack**: <Languages, frameworks, test runners, linters>
- **Naming & Structure Rules**: <Folder layout, response wrappers, error conventions>
- **Active Adapters**: <e.g., `REACT_COMPONENT_SOP`, `springboot-codebase-aligner`, `OJT_AVANTRADE` memory, or `generic`>

## 3. Data & Persistence Design
- **Entities / Tables / Migrations**: <Schema changes, indexes, constraints, or N/A>

## 4. Interface & API Contracts
- **Endpoints / CLI Commands / Function Signatures**:
  - Request / Input shape
  - Response / Output shape
  - Validation & Idempotency rules

## 5. Auth, Security & Error Handling Matrix
- **Authentication / Authorization**: <Roles, guards, token/session rules>
- **Error Matrix**: <Domain error -> HTTP/exit code -> client behavior>

## 6. Non-Functional Requirements & Observability
- **Performance / Limits**: <Timeouts, pagination, caching, rate limits>
- **Logging / Config / Env Vars**: <Structured logs, required env keys>

## 7. UI / Component Architecture *(skip if non-UI)*
- **Screens & Routes**: <List>
- **Component & Token Strategy**: <Reuse inventory, `ui/` vs `shared/` vs `features/`, 4-state coverage>
- **Mockup Decision**: `<generated at ./mockup/index.html | skipped by user | N/A non-UI>`

## 8. Verification Strategy
- **Unit / Integration Tests**: `<command>`
- **Linter / Typecheck**: `<command>`
- **E2E / Static Analysis**: `<command or N/A>`

## Decision Change Log

| Date | Affected ID | Action | Previous | Updated | Reason |
|---|---|---|---|---|---|
| - | - | - | - | - | - |
