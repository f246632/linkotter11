# Architecture Decision Records (ADR)

This directory contains Architecture Decision Records (ADRs) documenting significant architectural decisions made during the development of ASTROFORGE.

---

## What is an ADR?

An Architecture Decision Record captures a decision that has significant impact on the codebase architecture, design patterns, or development workflow. ADRs help:

- **Document why** decisions were made (not just what)
- **Preserve context** for future developers
- **Enable informed changes** by understanding past constraints
- **Avoid repeating discussions** about settled issues

---

## ADR Index

| ID | Title | Status | Date |
|----|-------|--------|------|
| [ADR-001](./ADR-001-structured-data-architecture.md) | Structured Data Architecture | Accepted | 2026-01-13 |
| [ADR-002](./ADR-002-component-registry-pattern.md) | Component Registry Pattern | Accepted | 2026-01-13 |
| [ADR-003](./ADR-003-multilingual-structured-data.md) | Multilingual Structured Data | Accepted | 2026-01-13 |
| [ADR-004](./ADR-004-universal-collection-handling.md) | Universal Collection Handling | Accepted | 2026-01-15 |
| [ADR-005](./ADR-005-draft-links.md) | Draft Links Pattern | Accepted | 2026-01-15 |
| [ADR-006](./ADR-006-acrobatic-component-architecture.md) | Acrobatic Component Architecture | Accepted | 2026-01-20 |
| [ADR-007](./ADR-007-sales-funnel-system.md) | Sales Funnel System | Accepted | 2026-01-16 |

---

## ADR Status

- **Proposed**: Under discussion
- **Accepted**: Decision made, implementation underway or complete
- **Deprecated**: No longer applies due to later decisions
- **Superseded**: Replaced by another ADR

---

## Creating New ADRs

Use the template at [ADR-TEMPLATE.md](./ADR-TEMPLATE.md) when creating new ADRs.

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

---

## Related Documentation

- [Developer Guide](../developer-guide/README.md)
- [Code Patterns](../developer-guide/PATTERNS.md)

---

*Last updated: 2026-01-20*
