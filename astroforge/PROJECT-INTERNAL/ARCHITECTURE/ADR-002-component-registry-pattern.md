# ADR-002: Component Registry Pattern

## Status

Accepted

## Date

2026-01-13

## Context

ASTROFORGE has a growing library of section components. We need a system that:

1. Documents available components and their variants
2. Defines expected props/content structure
3. Maps components to Schema.org types
4. Guides both AI agents and human developers
5. Potentially enables validation without code changes

### Options Considered

**Option A: Python-only definitions**
- All component definitions in Pydantic models
- Astro components infer from Python output
- Pros: Single source of truth, type safety
- Cons: Requires Python changes for new components

**Option B: External registry file (YAML/JSON)**
- Component definitions in separate registry file
- Python and Astro both read from registry
- Pros: Language-agnostic, easy to edit
- Cons: Sync issues, runtime parsing overhead

**Option C: Markdown documentation registry (chosen)**
- Human-readable registry in `.claude/memory/component-registry.md`
- Python models remain source of truth for validation
- Registry serves as documentation and planning tool
- Pros: Easy to read/edit, no runtime overhead, AI-friendly
- Cons: Manual sync with code required

## Decision

Use **Option C: Markdown documentation registry** with the following workflow:

1. **Registry as documentation**: `.claude/memory/component-registry.md` documents all components
2. **Python as validation**: Pydantic models in `sections.py` enforce structure
3. **Astro as presentation**: Components implement what Python provides
4. **Registry-first development**: New components added to registry before coding

### Registry Entry Format

```markdown
### `component-name`

**Purpose**: What the component does

**Variants**:
- `default` - Description
- `alt` - Description

**Schema.org Type**: TypeName

**Props**:
```typescript
interface Props {
  variant?: 'default' | 'alt';
  content: {
    // Content structure
  };
}
```

**YAML Example**:
```yaml
- type: "component-name"
  variant: "default"
  content:
    # Example content
```

**Files**:
- Component: path/to/component.astro
- Model: path/to/sections.py → ClassName

**Status**: implemented | planned | deprecated
```

### Workflow for New Components

1. Add entry to registry with `status: planned`
2. Create Pydantic model (validation)
3. Create Astro component (presentation)
4. Add structured data generation
5. Add styles to master.css
6. Update registry `status: implemented`

## Consequences

### Positive
- Single place to understand all components
- AI agents can read registry for context
- Easy to plan new components before coding
- Human-readable documentation

### Negative
- Registry can drift from code (manual sync)
- Not machine-validated against code
- Duplicate information (registry + models + components)

### Mitigations
- Sprint checklist includes registry update
- Consider future tooling to validate registry vs code
- Clear workflow documentation

## Future Considerations

If registry drift becomes problematic, we could:
1. Generate registry from Pydantic models
2. Add registry validation script
3. Use JSON Schema alongside markdown

For now, manual sync is acceptable given:
- Clear workflow documentation
- AI agents helping maintain consistency
- Relatively stable component set
