# CHECKPOINTS - Project Milestones

This directory contains checkpoint documentation for major project phases and milestones.

## What is a Checkpoint?

A checkpoint is a formal record of project state at a significant milestone. It captures:
- What was achieved (completed features and deliverables)
- Current system state (versions, configurations, metrics)
- Outstanding issues (known bugs, technical debt)
- Next steps (upcoming work and priorities)
- Lessons learned (insights and improvements)

## Purpose

Checkpoints serve multiple purposes:
1. **Historical Record** - Document project evolution over time
2. **Recovery Points** - Known-good states to reference or restore
3. **Progress Tracking** - Measure advancement toward project goals
4. **Knowledge Preservation** - Capture context and decisions
5. **Handoff Documentation** - Enable smooth transitions between team members

## When to Create a Checkpoint

Create a checkpoint when:
- Completing a major project phase (e.g., MVP, Beta, Release)
- Finishing a significant feature set
- Reaching a stable state after major refactoring
- Before starting high-risk changes
- At regular intervals (e.g., end of quarter, end of sprint)

## Checkpoint Template

Use [checkpoint-template.md](./checkpoint-template.md) when creating new checkpoints.

## Checkpoint Naming Convention

```
checkpoint-YYYY-MM-DD-brief-title.md
```

Examples:
- `checkpoint-2026-01-15-mvp-completion.md`
- `checkpoint-2026-02-01-enterprise-quality.md`
- `checkpoint-2026-03-15-dashboard-launch.md`

## Checkpoint Index

| Date | Checkpoint | Phase | Status |
|------|-----------|-------|--------|
| (None yet) | - | - | - |

*Checkpoints will be added as major milestones are reached.*

## Creating a Checkpoint

1. **Copy the template**: `cp checkpoint-template.md checkpoint-YYYY-MM-DD-title.md`
2. **Fill in all sections**:
   - Executive Summary
   - Achievements (completed deliverables)
   - System State (versions, metrics, test coverage)
   - Configuration Changes
   - Outstanding Issues
   - Next Steps
   - Lessons Learned
3. **Run verification**:
   - All tests passing
   - All validation passing
   - Documentation synchronized
4. **Commit the checkpoint**
5. **Update this index**

## Checkpoint Sections

### Executive Summary
High-level overview of what this checkpoint represents.

### Achievements
Bullet list of completed features, fixes, and improvements.

### System State
- Software versions (Python, Node, dependencies)
- Test coverage metrics
- Performance metrics
- Build status

### Configuration Changes
Notable changes to project configuration, structure, or tooling.

### Outstanding Issues
Known bugs, technical debt, and areas needing improvement.

### Next Steps
Prioritized list of upcoming work items.

### Lessons Learned
Insights gained, patterns discovered, and process improvements.

## Related Documentation

- [Project Elaboration](../MANAGEMENT/PROJECT-ELABORATION.md) - Overall project roadmap
- [Current Sprint](../MANAGEMENT/CURRENT-SPRINT.md) - Active work items
- [Work Orders](../WORK-ORDERS/) - Individual work tracking
- [CHANGELOG.md](../../CHANGELOG.md) - Detailed change history

## Best Practices

1. **Be comprehensive** - Capture complete system state
2. **Be honest** - Document both successes and challenges
3. **Be specific** - Include concrete metrics and examples
4. **Be forward-looking** - Identify next steps clearly
5. **Verify first** - Only checkpoint when system is stable and verified

## Checkpoint Protocol

See [../GUIDES/CHECKPOINT-PROTOCOL.md](../GUIDES/CHECKPOINT-PROTOCOL.md) for the detailed protocol on creating and managing checkpoints.
