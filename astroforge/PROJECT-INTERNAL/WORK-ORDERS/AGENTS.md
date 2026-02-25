# WORK-ORDERS - Work Tracking

This directory contains individual work orders documenting completed and in-progress work.

## What is a Work Order?

A Work Order is a formal document that tracks a specific piece of development work. It captures:
- What was done (scope and objectives)
- Why it was done (context and authorization)
- How it was done (technical approach)
- What changed (files modified, lines changed)
- Time expenditure (estimated vs actual)
- Verification results (tests, builds, validation)

## Work Order Index

| ID | Title | Status | Date |
|----|-------|--------|------|
| [WO-001](./WO-001-enterprise-transformation.md) | Enterprise Transformation Initiative | IN_PROGRESS | 2026-01-18 |

## Creating Work Orders

Before starting significant work:
1. Check [PROJECT-ELABORATION.md](../MANAGEMENT/PROJECT-ELABORATION.md) for authorization
2. Create a work order documenting the planned work
3. Complete the work following the specification
4. Update the work order with results and verification
5. Mark the work order as complete

## Work Order Template

```markdown
# Work Order WO-XXX: Brief Title

**Created**: YYYY-MM-DD
**Status**: DRAFT | IN_PROGRESS | COMPLETED | CANCELLED
**Priority**: P0 (Critical) | P1 (High) | P2 (Medium) | P3 (Low)
**Estimated Effort**: X hours/days/sessions

---

## Authorization

Task Reference: PROJECT-ELABORATION.md, Phase X, Task Y.Z

## Scope

Brief description of what this work order covers.

## Objectives

1. Specific goal 1
2. Specific goal 2
3. Specific goal 3

## Deliverables

### Completed
- [x] Item 1
- [x] Item 2

### In Progress
- [ ] Item 3

### Pending
- [ ] Item 4

## Technical Approach

Description of how the work will be/was implemented.

## Files Changed

| File | Action | Lines Changed |
|------|--------|---------------|
| path/to/file.py | Modified | +50, -20 |
| path/to/new.py | Created | +200 |

## Verification

- Build Status: ✓ Pass / ✗ Fail
- Test Status: ✓ Pass / ✗ Fail
- Validation: ✓ Pass / ✗ Fail

## Time Expenditure

- Estimated: X hours
- Actual: Y hours
- Variance: +/- Z hours

## Notes

Any additional observations, learnings, or follow-up items.

---

*Completed by: [Name/Agent]*
*Completion Date: YYYY-MM-DD*
```

## Work Order Lifecycle

1. **DRAFT** - Work order created, planning in progress
2. **IN_PROGRESS** - Work actively being executed
3. **COMPLETED** - All deliverables complete and verified
4. **CANCELLED** - Work order abandoned (with explanation)

## Registry System

Future enhancement: Work orders will be tracked in `registry.json` for programmatic access and coordination between agents.

## Purpose

Work Orders provide:
- **Traceability** - Track what work was done and why
- **Continuity** - Future agents/developers understand past work
- **Accountability** - Clear ownership and completion criteria
- **Knowledge Capture** - Technical decisions and approaches documented
- **Time Tracking** - Effort estimation and actual time spent

## Related Documentation

- [Project Elaboration](../MANAGEMENT/PROJECT-ELABORATION.md) - Authorized work items
- [Current Sprint](../MANAGEMENT/CURRENT-SPRINT.md) - Active tasks
- [Architecture ADRs](../ARCHITECTURE/) - Architectural decisions
- [GOTCHAS.md](../GUIDES/GOTCHAS.md) - Lessons learned

## Best Practices

1. **Create work orders BEFORE starting work** - Planning first
2. **Keep scope focused** - One work order = one logical unit of work
3. **Document changes thoroughly** - List all files modified
4. **Verify completion** - Run tests, builds, validation before marking complete
5. **Update related docs** - If you change code, update corresponding guides
6. **Cross-reference** - Link to ADRs, tasks, and related work orders
