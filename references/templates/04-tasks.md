# Project Tasks: `<slug>`

- **Based On**: [02-spec.md](./02-spec.md), [03-architecture.md](./03-architecture.md)
- **Mockup Reference**: `<./mockup/ or N/A>`

## Execution Checklist

> Keep each task atomic, single-layer where possible, and tied to Spec IDs (`FR-*`, `AC-*`, `BR-*`).

- [ ] `T-01`: <Short imperative task title> (`layer: be|fe|core`, `refs: FR-01, AC-01`)
  - **Files**: `<path/to/file1>`, `<path/to/test1>`
  - **Depends On**: `none`
  - **Details**: <Exact implementation & convention notes>
  - **Verify**: `<exact test/lint command>`

- [ ] `T-02`: <Next atomic task> (`layer: fe|be|core`, `refs: FR-01, AC-01`)
  - **Files**: `<path/to/file2>`
  - **Depends On**: `T-01`
  - **Details**: <Exact implementation notes>
  - **Verify**: `<exact test/lint command>`

## Parallelization Groups
- **Wave 1**: `T-01`
- **Wave 2**: `T-02`
