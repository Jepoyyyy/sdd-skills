# Functional Specification & Business Flow (FSD): `<slug>`

- **Version**: `1.0`
- **Based On**: [01-discovery-log.md](./01-discovery-log.md)

## Spec Index

### Business Flows (`BF-*`)
| ID | Flow Name | Primary Actor | Status | Refs |
|---|---|---|---|---|
| `BF-01` | <Main flow name> | <Actor> | `ACTIVE` | `D-001` |

### Functional Requirements (`FR-*`)
| ID | Requirement | Status | Refs |
|---|---|---|---|
| `FR-01` | <Concrete capability> | `ACTIVE` | `D-001`, `BF-01` |

### Business Rules & Edge Cases (`BR-*`)
| ID | Rule / Constraint | Status | Refs |
|---|---|---|---|
| `BR-01` | <Validation or invariant> | `ACTIVE` | `BF-01` |

### Acceptance Criteria (`AC-*`)
| ID | Verifiable Criterion (Given / When / Then) | Status | Refs |
|---|---|---|---|
| `AC-01` | Given ..., when ..., then ... | `ACTIVE` | `FR-01`, `BR-01` |

## Detailed Business Flows

### `BF-01`: <Flow Name>

```mermaid
flowchart TD
    A[Start] --> B[Action]
    B --> C{Decision?}
    C -->|Yes| D[Success End State]
    C -->|No| E[Error / Recovery Path]
```

- **Happy Path**: 1. ... 2. ...
- **Exception / Edge Paths**: ...
- **Final Application Outcome**: <Exact visible/persisted result>

## Decision Change Log

| Date | Affected ID | Action | Previous | Updated | Reason |
|---|---|---|---|---|---|
| - | - | - | - | - | - |
