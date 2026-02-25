# Maintaining the AI Config Creation Guide

> **FUNDAMENTAL RULE**: The `docs/ai-config-creation-guide/` folder is the single source of truth for external AI agents creating website configurations. It MUST be kept in strict synchronization with the codebase.

---

## Purpose & Audience

### What This Guide Is For

The `docs/ai-config-creation-guide/` is **NOT** for human developers working on ASTROFORGE. It is exclusively for:

- **AI Coding Agents** (Claude, GPT, etc.) that use ASTROFORGE to generate websites
- **Automated Systems** that create website configurations programmatically
- **Third-party Integrations** that generate YAML configs for ASTROFORGE

### What Human Developers Should Use Instead

Human developers working on the framework should use:
- `docs/developer-guide/` - For framework development
- `docs/adr/` - For architectural decisions
- Source code and inline comments - For implementation details

---

## Synchronization Protocol

### When to Update the AI Config Guide

The AI Config Guide MUST be updated whenever:

| Change Type | Files Affected | Guide Update Required |
|-------------|----------------|----------------------|
| New section component | `src_py/config_models/sections/` | COMPONENT-CATALOG.md |
| New component variant | `templates_astro/src/components/sections/` | COMPONENT-VARIANTS.md |
| New schema type | `src_py/jsonld/`, `src_py/schema_registry/` | README.md, SCHEMA-REFERENCE.md |
| New config field | `src_py/config_models/` | README.md, SYNTAX-RULES.md |
| New validation rule | `src_py/validator/`, `scripts/validators/` | functions/ai-validation-functions.md |
| Changed field names | Any Pydantic model | All affected files |
| New collection feature | `src_py/generator/collection_processor.py` | UNIVERSAL-COLLECTIONS.md |
| Breaking change | Any | ALL files + COMMON-ERRORS.md |

### Synchronization Checklist

Before any PR that modifies the framework, run this checklist:

```
□ Does this change add/modify a section component?
  → Update COMPONENT-CATALOG.md
  → Add usage example with all required fields
  → Document Schema.org mapping

□ Does this change add/modify a component variant?
  → Update COMPONENT-VARIANTS.md
  → Add visual description of variant

□ Does this change add/modify a Pydantic model field?
  → Update README.md config templates
  → Update SYNTAX-RULES.md if validation rules change
  → Update functions/ai-validation-functions.md

□ Does this change add/modify a schema type?
  → Update SCHEMA-REFERENCE.md
  → Update README.md schema tables
  → Update collection schema_type documentation

□ Does this change add/modify validation logic?
  → Update functions/ai-validation-functions.md
  → Update COMMON-ERRORS.md with new error messages

□ Does this change affect the precompiler workflow?
  → Update PRECOMPILER-WORKFLOW.md
  → Update dependency documentation

□ Have you tested the AI guide with the test prompt?
  → Run AI-TEST-PROMPT.md through an AI
  → Verify generated config passes `just validate`
```

---

## Audit Functions

Use these functions to verify the AI Config Guide is synchronized with the codebase.

### Function: `audit_section_components()`

Compares documented components against actual implementations.

```bash
# Run this to find undocumented components
python3 -c "
import os
import re

# Get all section types from Pydantic models
section_file = 'src_py/config_models/sections/section.py'
with open(section_file, 'r') as f:
    content = f.read()

# Extract SECTION_TYPE_CONTENT_MAP keys
pattern = r'\"([a-z_]+)\":\s*\w+SectionContentModel'
code_sections = set(re.findall(pattern, content))

# Get documented sections from COMPONENT-CATALOG.md
catalog_file = 'docs/ai-config-creation-guide/COMPONENT-CATALOG.md'
with open(catalog_file, 'r') as f:
    catalog = f.read()

# Extract type keys from tables
pattern = r'\|\s*\[.*?\]\(.*?\)\s*\|\s*\`([a-z_]+)\`'
doc_sections = set(re.findall(pattern, catalog))

# Find gaps
undocumented = code_sections - doc_sections
deprecated = doc_sections - code_sections

print('=== SECTION COMPONENT AUDIT ===')
print(f'Total in code: {len(code_sections)}')
print(f'Total documented: {len(doc_sections)}')
print()
if undocumented:
    print('UNDOCUMENTED COMPONENTS (add to COMPONENT-CATALOG.md):')
    for s in sorted(undocumented):
        print(f'  - {s}')
else:
    print('✓ All components documented')
print()
if deprecated:
    print('DOCUMENTED BUT NOT IN CODE (remove from COMPONENT-CATALOG.md):')
    for s in sorted(deprecated):
        print(f'  - {s}')
else:
    print('✓ No deprecated documentation')
"
```

### Function: `audit_schema_types()`

Compares documented schema types against actual implementations.

```bash
# Run this to find undocumented schema types
python3 -c "
import os
import re

# Get schema types from jsonld builder
builder_file = 'src_py/jsonld/builder.py'
with open(builder_file, 'r') as f:
    content = f.read()

# Extract SCHEMA_TYPE_MAP keys
pattern = r'\"(\w+)\":\s*self\._build'
code_schemas = set(re.findall(pattern, content))

# Get schema types from schema_registry
registry_file = 'src_py/schema_registry/types.py'
with open(registry_file, 'r') as f:
    registry = f.read()

# Extract class names that are schema types
pattern = r'class\s+(\w+)Schema'
registry_schemas = set(re.findall(pattern, registry))

all_schemas = code_schemas | registry_schemas

# Get documented schemas from README
readme_file = 'docs/ai-config-creation-guide/README.md'
with open(readme_file, 'r') as f:
    readme = f.read()

# Extract schema_type values
pattern = r'\`(\w+)\`\s*\|'
doc_schemas = set(re.findall(pattern, readme))

print('=== SCHEMA TYPE AUDIT ===')
print(f'Total in code: {len(all_schemas)}')
print(f'Total documented: {len(doc_schemas)}')
print()
undocumented = all_schemas - doc_schemas
if undocumented:
    print('UNDOCUMENTED SCHEMAS (add to README.md):')
    for s in sorted(undocumented):
        print(f'  - {s}')
else:
    print('✓ All schemas documented')
"
```

### Function: `audit_config_fields()`

Verifies all required Pydantic model fields are documented.

```bash
# Run this to audit site_config required fields
python3 -c "
import ast
import os

# Parse site.py to get required fields
site_file = 'src_py/config_models/site.py'
with open(site_file, 'r') as f:
    content = f.read()

# Find SiteConfigModel class and its fields
# Look for fields without default values (required)
import re

# Get class definition
class_pattern = r'class SiteConfigModel.*?(?=\nclass |\Z)'
match = re.search(class_pattern, content, re.DOTALL)
if match:
    class_content = match.group(0)

    # Find required fields (no default, no Optional)
    field_pattern = r'^\s+(\w+):\s*(?!Optional)(\w+)(?:\s*=\s*Field\(|$)'
    fields = re.findall(field_pattern, class_content, re.MULTILINE)

    required_fields = [f[0] for f in fields if '=' not in f[0]]

    print('=== SITE CONFIG REQUIRED FIELDS ===')
    print('Required in Pydantic model:')
    for f in sorted(required_fields):
        print(f'  - {f}')
"
```

### Function: `audit_validation_functions()`

Compares validation logic in code vs. AI validation pseudocode.

```bash
# Run this to check validation function coverage
python3 -c "
import os
import re

# Get validation rules from Python validators
validator_files = [
    'src_py/validator/config_validator.py',
    'src_py/validator/comprehensive_validator.py',
    'src_py/validator/output_validator.py',
]

code_checks = set()
for vf in validator_files:
    if os.path.exists(vf):
        with open(vf, 'r') as f:
            content = f.read()
        # Extract check names from error codes
        pattern = r'\[([A-Z_]+)\]'
        code_checks.update(re.findall(pattern, content))

# Get documented validation checks
ai_val_file = 'docs/ai-config-creation-guide/functions/ai-validation-functions.md'
with open(ai_val_file, 'r') as f:
    doc = f.read()

# Extract function names
pattern = r'validate_(\w+)\('
doc_functions = set(re.findall(pattern, doc))

print('=== VALIDATION AUDIT ===')
print(f'Error codes in Python validators: {len(code_checks)}')
print()
print('Error codes found:')
for c in sorted(code_checks):
    print(f'  - {c}')
print()
print(f'Validation functions documented: {len(doc_functions)}')
for f in sorted(doc_functions):
    print(f'  - validate_{f}()')
"
```

---

## Test Protocol: AI Config Guide Verification

### Test 1: Generate Config with AI

1. Copy the contents of `AI-TEST-PROMPT.md`
2. Provide it to an AI agent (Claude, GPT, etc.)
3. Save the AI's output to `config/ai_test/`
4. Run validation

```bash
# After saving AI output
just ai-check ai_test    # Quick syntax check
just web ai_test         # Generate site
just validate ai_test    # Full validation
```

**Expected Result**: 0 errors, only warnings acceptable

### Test 2: Verify Component Coverage

```bash
# Ensure all components can be used by AI
python3 -c "
# For each documented component, verify it can be instantiated
from src_py.config_models.sections.section import SECTION_TYPE_CONTENT_MAP

for type_key, model_class in SECTION_TYPE_CONTENT_MAP.items():
    # Try to get required fields
    required = [
        f for f, info in model_class.model_fields.items()
        if info.is_required()
    ]
    print(f'{type_key}: requires {required}')
"
```

### Test 3: Verify Schema Generation

```bash
# For each schema type, verify JSON-LD can be generated
python3 -c "
from src_py.jsonld.builder import JsonLdBuilder

builder = JsonLdBuilder()
schema_types = ['BlogPosting', 'Course', 'Event', 'Product', 'Recipe', 'Person']

for st in schema_types:
    try:
        # Check if builder method exists
        method_name = f'_build_{st.lower()}'
        if hasattr(builder, method_name):
            print(f'✓ {st}: builder method exists')
        else:
            print(f'✗ {st}: NO builder method')
    except Exception as e:
        print(f'✗ {st}: {e}')
"
```

---

## Update Procedures

### Adding a New Section Component

1. **Create the Pydantic model** in `src_py/config_models/sections/content.py`
2. **Register in section map** in `src_py/config_models/sections/section.py`
3. **Create Astro component** in `templates_astro/src/components/sections/`
4. **Update AI Guide**:
   ```markdown
   # In COMPONENT-CATALOG.md, add to appropriate category:
   | [Component Name](#component-name) | `type_key` | implemented | Description |

   # Add detailed section with:
   ## Component Name

   **Type Key**: `type_key`
   **Schema.org**: SchemaType

   ### Required Fields
   - field1: description
   - field2: description

   ### Example
   ```yaml
   - type: "type_key"
     id: "example-id"
     content:
       field1: "value"
       field2: "value"
   ```
   ```

5. **Update validation functions** if component has special rules
6. **Run test protocol** to verify

### Adding a New Config Field

1. **Add to Pydantic model**
2. **Update AI Guide**:
   - If required: Add to SYNTAX-RULES.md required fields section
   - Add to README.md config templates
   - Add to ai-validation-functions.md

3. **Test with AI-TEST-PROMPT.md**

### Changing Validation Rules

1. **Update Python validator**
2. **Update ai-validation-functions.md** with matching pseudocode
3. **Update COMMON-ERRORS.md** if new error messages
4. **Regenerate ai_test** and verify

---

## File Ownership Matrix

| AI Guide File | Source of Truth | Sync Frequency |
|---------------|-----------------|----------------|
| README.md | `src_py/config_models/site.py`, `src_py/config_models/page.py` | Every model change |
| COMPONENT-CATALOG.md | `src_py/config_models/sections/section.py` | Every component change |
| COMPONENT-VARIANTS.md | `templates_astro/src/components/sections/*.astro.j2` | Every template change |
| SCHEMA-REFERENCE.md | `src_py/jsonld/`, `src_py/schema_registry/` | Every schema change |
| SYNTAX-RULES.md | Pydantic model validators, Field constraints | Every validation change |
| UNIVERSAL-COLLECTIONS.md | `src_py/config_models/collections.py` | Every collection change |
| ai-validation-functions.md | `src_py/validator/`, `scripts/validators/` | Every validator change |
| COMMON-ERRORS.md | Actual error messages from validators | Every error change |
| AI-TEST-PROMPT.md | Current working example | After major changes |
| PRECOMPILER-WORKFLOW.md | `src_py/generator/main.py` | Every generator change |

---

## Automation Scripts

### Pre-commit Hook (Recommended)

Add to `.git/hooks/pre-commit`:

```bash
#!/bin/bash

# Check if config_models changed
if git diff --cached --name-only | grep -q "src_py/config_models/"; then
    echo "⚠️  Config models changed - verify AI guide is updated"
    echo "   Run: python3 scripts/audit_ai_guide.py"
fi

# Check if validators changed
if git diff --cached --name-only | grep -q "src_py/validator/\|scripts/validators/"; then
    echo "⚠️  Validators changed - update ai-validation-functions.md"
fi

# Check if jsonld changed
if git diff --cached --name-only | grep -q "src_py/jsonld/\|src_py/schema_registry/"; then
    echo "⚠️  Schema code changed - update SCHEMA-REFERENCE.md"
fi
```

### CI Check (Recommended)

Add to CI pipeline:

```yaml
ai-guide-sync-check:
  script:
    - python3 scripts/audit_ai_guide.py
    - just ai-check ai_test
  allow_failure: false
```

---

## Summary of Rules

1. **AI Guide is for external AI agents** - not human developers
2. **Every framework change** must be reflected in the AI guide
3. **Run audit functions** before merging PRs
4. **Test with AI-TEST-PROMPT.md** after major changes
5. **Validation pseudocode** must match actual Python validators
6. **All 47 section components** must be documented
7. **All schema types** must be documented with use cases
8. **All config fields** must have examples
9. **Breaking changes** require updates to ALL guide files

---

*Last updated: 2026-01-17*
