# ASTROFORGE AI Validation Functions

This directory contains validation function definitions and workflows for AI agents creating ASTROFORGE website configurations.

## Contents

| File | Purpose |
|------|---------|
| [**ai-validation-functions.md**](./ai-validation-functions.md) | **Comprehensive AI validation pseudocode (NEW - USE THIS)** |
| [validation-functions.md](./validation-functions.md) | Complete function definitions for validation and repair |
| [validation-workflow.md](./validation-workflow.md) | Step-by-step workflow for creating validated configs |

## Which Document to Use

- **AI Agents creating configs**: Use [ai-validation-functions.md](./ai-validation-functions.md) - it has complete pseudocode for all validation scenarios including requirement chains, precompiler workflow awareness, and output validation.

- **Reference for specific functions**: Use [validation-functions.md](./validation-functions.md) - detailed function signatures and examples.

- **Understanding the workflow**: Use [validation-workflow.md](./validation-workflow.md) - step-by-step process.

## Quick Start

1. When creating any config file, use validation functions to check your work
2. Follow the workflow for each page you create
3. Fix errors immediately before proceeding
4. Run final validation with `just validate <project>`

## Key Functions

### Validation Functions

| Function | Purpose |
|----------|---------|
| `validate_site_config()` | Check site_config.yaml structure |
| `validate_page_structure()` | Check page file has required fields |
| `validate_translation_sync()` | Ensure sections match across languages |
| `validate_content_parity()` | Ensure list counts match across languages |
| `validate_slugs()` | Ensure URLs are translated |
| `validate_full_project()` | Run all checks on entire project |

### Repair Functions

| Function | Purpose |
|----------|---------|
| `repair_missing_language()` | Add missing language block |
| `repair_section_mismatch()` | Fix section structure differences |
| `repair_content_parity()` | Add missing list items |
| `repair_slugs()` | Generate translated slug suggestions |

## Validation Workflow Summary

```
1. Create site_config.yaml → validate_site_config()
2. For each page:
   a. Create with ALL languages
   b. validate_page_structure()
   c. validate_translation_sync()
   d. validate_content_parity()
   e. validate_slugs()
   f. Fix any errors → Re-validate
3. validate_full_project()
4. Run: just validate <project>
```

## See Also

- [AI Guide README](../README.md) - Main AI guide
- [Precompiler Workflow](../PRECOMPILER-WORKFLOW.md) - How generation works
- [Universal Collections](../UNIVERSAL-COLLECTIONS.md) - Any collection type
- [Component Catalog](../COMPONENT-CATALOG.md) - Available components
- [Sample Configs](../sample-configs/) - Example configurations

---

*Last updated: 2026-01-17*
