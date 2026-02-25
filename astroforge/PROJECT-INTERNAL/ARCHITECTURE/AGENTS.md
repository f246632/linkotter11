# ARCHITECTURE - Architecture Decision Records (ADRs)

This directory contains Architecture Decision Records (ADRs) documenting significant architectural decisions made during the development of ASTROFORGE.

## What is an ADR?

An Architecture Decision Record captures a decision that has significant impact on the codebase architecture, design patterns, or development workflow. ADRs help:

- **Document why** decisions were made (not just what)
- **Preserve context** for future developers
- **Enable informed changes** by understanding past constraints
- **Avoid repeating discussions** about settled issues

## ADR Index

| ID | Title | Status | Date |
|----|-------|--------|------|
| [ADR-001](./ADR-001-structured-data-architecture.md) | Structured Data Architecture | Accepted | 2026-01-13 |
| [ADR-002](./ADR-002-component-registry-pattern.md) | Component Registry Pattern | Accepted | 2026-01-13 |
| [ADR-003](./ADR-003-multilingual-structured-data.md) | Multilingual Structured Data | Accepted | 2026-01-13 |
| [ADR-004](./ADR-004-universal-collection-handling.md) | Universal Collection Handling | Accepted | 2026-01-15 |
| [ADR-005](./ADR-005-url-flattening.md) | URL Flattening | Accepted | 2026-01-15 |
| [ADR-006](./ADR-006-acrobatic-component-architecture.md) | Acrobatic Component Architecture | Accepted | 2026-01-20 |
| [ADR-007](./ADR-007-sales-funnel-system.md) | Sales Funnel System | Accepted | 2026-01-16 |
| [ADR-008](./ADR-008-fingerprint-system.md) | Fingerprint System | Accepted | (date) |
| [ADR-009](./ADR-009-STRATEGIC-PIVOT-CONFIG-MODELS-FIRST.md) | Strategic Pivot: Config Models First | Accepted | 2026-01-29 |

## ADR Status

- **Proposed**: Under discussion
- **Accepted**: Decision made, implementation underway or complete
- **Deprecated**: No longer applies due to later decisions
- **Superseded**: Replaced by another ADR

## Creating New ADRs

Use the template at [adr-template.md](./adr-template.md) when creating new ADRs.

### When to Create an ADR

Create an ADR when making decisions about:

- Core architecture patterns
- Technology choices (frameworks, libraries)
- Data models and schema design
- API contracts and interfaces
- Performance trade-offs
- Security approaches
- Development workflow changes

### ADR Naming Convention

```
ADR-XXX-short-title.md
```

Where `XXX` is the next sequential number.

## Related Documentation

- [Developer Guide](../KNOWLEDGE/DEVELOPER-GUIDE.md)
- [Code Patterns](../GUIDES/PATTERNS.md)
- [Project Elaboration](../MANAGEMENT/PROJECT-ELABORATION.md)

## Reading ADRs

ADRs should be read when:
1. Starting work on the project (read all accepted ADRs)
2. Proposing new features that might conflict with existing decisions
3. Debugging issues related to architectural patterns
4. Onboarding new team members

Critical ADRs for understanding the system:
- **ADR-001**: Foundation of the structured data system
- **ADR-004**: How collections work (universal pattern)
- **ADR-005**: URL structure and flattening rules
- **ADR-009**: Current strategic direction
