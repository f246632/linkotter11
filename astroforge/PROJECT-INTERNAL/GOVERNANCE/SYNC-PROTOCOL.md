# SYNC-PROTOCOL: Maintaining ONE Source of Truth

**Status:** MANDATORY - IRON LAW
**Created:** 2026-01-28
**Last Updated:** 2026-01-28

---

## Core Principle

**ONE SOURCE OF TRUTH: Code, Schemas, Validators, and AI Guides MUST be synchronized.**

Any change to one REQUIRES immediate updates to all related components. This is not optional.

---

## The Problem We're Solving

When code, schemas, validators, and AI documentation drift apart:
- ❌ AI generates configs that fail validation
- ❌ Validators reject valid user inputs
- ❌ Documentation lies about what fields are available
- ❌ Developers and AI work with different assumptions
- ❌ Testing becomes impossible (which schema version?)

**Result:** System breaks. Trust evaporates.

---

## The Iron Law

```
IF you change ANY of:
  - Pydantic model schemas (src_py/config_models/)
  - Validation logic (src_py/validator/)
  - Config structure (config/*/site_config.yaml)
  - Generator behavior (src_py/generator/)
  - Section components (templates_astro/src/components/sections/)

THEN you MUST update ALL of:
  - AI generation guides (PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/)
  - MCP server schemas (src_py/mcp_server/)
  - Validation test cases (tests/)
  - Example configs (PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/sample-configs/)
  - SCHEMA-REFERENCE.md field documentation
```

**No exceptions. No "I'll do it later". No "it's just a small change".**

---

## Synchronization Matrix

| Change Type | Required Updates |
|-------------|------------------|
| **Add Pydantic field** | 1. Update model in `src_py/config_models/`<br>2. Document in `AI-CONFIG-GUIDE/SCHEMA-REFERENCE.md`<br>3. Add example in `AI-CONFIG-GUIDE/COMPONENT-CATALOG.md`<br>4. Update MCP model registry<br>5. Add test case in `tests/`<br>6. Add to example configs in `sample-configs/` |
| **Remove Pydantic field** | 1. Remove from model in `src_py/config_models/`<br>2. Remove from `SCHEMA-REFERENCE.md`<br>3. Remove from `COMPONENT-CATALOG.md`<br>4. Update MCP model registry<br>5. Remove from test cases<br>6. Remove from example configs<br>7. **MIGRATION:** Add to deprecated fields list |
| **Change field type** | 1. Update model in `src_py/config_models/`<br>2. Update in `SCHEMA-REFERENCE.md`<br>3. Update examples in `COMPONENT-CATALOG.md`<br>4. Update MCP schema<br>5. Update test cases<br>6. Update validation logic if needed |
| **Add validation rule** | 1. Add validator to model<br>2. Document in `SCHEMA-REFERENCE.md`<br>3. Add to `SYNTAX-RULES.md`<br>4. Add test case<br>5. Add example of valid/invalid in `COMMON-ERRORS.md` |
| **Add new section type** | 1. Create Pydantic model in `src_py/config_models/sections/`<br>2. Create Astro component in `templates_astro/src/components/sections/`<br>3. Document in `COMPONENT-CATALOG.md`<br>4. Add to `SCHEMA-REFERENCE.md`<br>5. Register in MCP server<br>6. Add example in `sample-configs/`<br>7. Add generator logic if needed |

---

## Testing Strategy Shift

**OLD (WRONG):** Test through conversation with Claude in this interface
**NEW (CORRECT):** Test through frontend UI with headless Claude Code

### Why This Matters

When testing through conversation:
- We see intermediate steps
- We can guide Claude
- We can fix issues manually
- **FALSE SENSE OF SECURITY**

When testing through headless UI:
- Claude runs autonomously
- No human guidance
- Must work first time
- **REAL WORLD CONDITIONS**

### The New Testing Loop

```
1. Make code/schema change
2. Update all AI guides (SYNC-PROTOCOL)
3. Restart backend (picks up new code)
4. Test via UI (http://localhost:8000)
5. Check generated YAML visually
6. If broken → fix guides/code, go to step 2
7. If working → commit everything together
```

---

## Validation Flow

The system has THREE validation points. ALL must pass:

### 1. Claude Self-Validation (BEFORE output)

Claude MUST:
1. Query `config://models/SiteConfigModel/schema` from MCP
2. Generate YAML config
3. Call `validate_yaml_config` tool
4. If validation fails, fix and validate again
5. Only return output after validation passes

**Backend enforcement:** Check that output contains no Python object tags

### 2. Backend Validation (AFTER Claude output)

Backend MUST:
1. Parse YAML
2. Validate against SiteConfigModel
3. Serialize with `mode='json'` (no Python objects)
4. Return pure YAML (no `!!python/object` tags)

**Result:** HTTP 400 if validation fails, HTTP 200 with clean YAML if passes

### 3. UI Visualization (User feedback)

UI MUST:
1. Parse returned YAML
2. Display structured sections
3. Show validation errors if any

**User can see:** Config structure, field values, validation status

---

## Output Format Requirements

### ✅ CORRECT Output

```yaml
project_name: my_business
site_domain: https://www.example.com
site_name: My Business
languages:
- code: en
  name: English
  og_locale: en_US
```

Pure YAML. No decorations. Directly parseable.

### ❌ WRONG Output

```yaml
Here's your config:

```yaml
project_name: my_business
...
```
```

or

```yaml
project_name: my_business
site_domain: !!python/object:pydantic.networks.HttpUrl
  _url: !!python/object/new:pydantic_core._pydantic_core.Url
  - https://www.example.com/
```

or

```yaml
# Generated by Claude
project_name: my_business
```

**Why wrong:**
- Markdown blocks break parsing
- Python object tags break visualization
- Comments/explanations are noise
- User just wants YAML

---

## Pre-Commit Checklist

Before committing ANY change:

- [ ] **Code changed?** Updated corresponding AI guides?
- [ ] **Schema changed?** Updated SCHEMA-REFERENCE.md?
- [ ] **Validator changed?** Updated COMMON-ERRORS.md?
- [ ] **Component changed?** Updated COMPONENT-CATALOG.md?
- [ ] **MCP server updated?** Registry includes new models?
- [ ] **Test cases updated?** Coverage for new fields/validators?
- [ ] **Example configs updated?** Sample shows new structure?
- [ ] **Tested via UI?** (not just conversation)
- [ ] **Output is pure YAML?** (no Python objects)
- [ ] **All three validation points pass?**

**If ANY checkbox is unchecked → DO NOT COMMIT.**

---

## Enforcement Mechanisms

### 1. Automated Checks (TODO)

```bash
just validate-sync  # Check code/docs synchronization
just test-ai-generation  # Test headless Claude generation
just verify-mcp  # Verify MCP server exposes all models
```

### 2. Pre-Commit Hook (TODO)

Prevent commits if:
- Model changed but SCHEMA-REFERENCE.md timestamp unchanged
- New model not in MCP registry
- Example configs invalid against current schema

### 3. CI Pipeline (TODO)

On pull request:
- Validate all example configs
- Test headless Claude generation
- Check docs are up to date
- Verify MCP server loads

---

## Workflow Example

**Scenario:** Add new field `price_range` to `SiteConfigModel`

### Step 1: Change Code

```python
# src_py/config_models/site.py
class SiteConfigModel(BaseModel):
    # ... existing fields ...
    price_range: Literal["$", "$$", "$$$", "$$$$"] | None = None
```

### Step 2: Update AI Guides

**SCHEMA-REFERENCE.md:**
```markdown
### price_range
- **Type:** String (literal)
- **Options:** "$", "$$", "$$$", "$$$$"
- **Required:** No
- **Description:** Price range indicator for Schema.org
- **Example:** "$$"
```

**SYNTAX-RULES.md:**
```markdown
### Price Range Format
Must be one of: "$", "$$", "$$$", "$$$$"

Mapping:
- $ = Under $10
- $$ = $10-$30
- $$$ = $30-$60
- $$$$ = Over $60
```

**COMPONENT-CATALOG.md:**
```markdown
Add example showing price_range in site_identity section
```

### Step 3: Update MCP Server

MCP auto-discovers from model registry, but verify:
```bash
poetry run python -c "from src_py.mcp_server.model_registry import registry; print('SiteConfigModel' in registry.list_models())"
```

### Step 4: Update Tests

```python
# tests/test_site_config.py
def test_price_range_valid():
    config = SiteConfigModel(price_range="$$", ...)
    assert config.price_range == "$$"

def test_price_range_invalid():
    with pytest.raises(ValidationError):
        SiteConfigModel(price_range="$$$$$", ...)
```

### Step 5: Update Example Configs

```yaml
# PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/sample-configs/restaurant.yaml
site_identity:
  type: Restaurant
  name: Italian Bistro
  price_range: "$$$"  # NEW FIELD
```

### Step 6: Test Via UI

```bash
# Start backend
cd editor/backend && poetry run uvicorn main:app

# Open browser: http://localhost:8000
# Generate config for restaurant
# Check that price_range appears in output
```

### Step 7: Commit Everything Together

```bash
git add src_py/config_models/site.py
git add PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/SCHEMA-REFERENCE.md
git add PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/SYNTAX-RULES.md
git add PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/COMPONENT-CATALOG.md
git add PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/sample-configs/restaurant.yaml
git add tests/test_site_config.py

git commit -m "feat: add price_range field to SiteConfigModel

- Added price_range field with literal type validation
- Updated SCHEMA-REFERENCE.md with field documentation
- Updated SYNTAX-RULES.md with format rules
- Updated COMPONENT-CATALOG.md with examples
- Updated sample restaurant config
- Added test cases for valid/invalid values

All changes maintain sync between code, schemas, and AI guides per SYNC-PROTOCOL.md"
```

---

## Critical Success Factors

### 1. Structured Output

Claude MUST produce pure YAML:
- No markdown code blocks
- No explanations or comments
- No Python object serialization tags
- Directly parseable by `yaml.safe_load()`

**Enforcement:** Backend validates and re-serializes with `mode='json'`

### 2. Self-Validation

Claude MUST validate before returning:
- Query schema from MCP
- Generate config
- Call `validate_yaml_config` tool
- Fix errors if validation fails
- Only return after validation passes

**Enforcement:** Prompt explicitly requires this workflow

### 3. One Source of Truth

All changes synchronized:
- Code defines truth
- Schemas document truth
- Validators enforce truth
- AI guides explain truth
- Tests verify truth

**Enforcement:** Pre-commit checklist, automated checks (TODO)

---

## Monitoring & Metrics

Track these metrics to ensure sync health:

- **AI Generation Success Rate:** % of UI generations that validate
- **Schema Coverage:** % of Pydantic fields documented in guides
- **Test Coverage:** % of fields with test cases
- **MCP Sync:** % of models exposed via MCP server
- **Example Config Validity:** % of sample configs that validate

**Target:** 100% across all metrics

---

## When Things Break

If UI generation fails:

1. **Check backend logs:** `/tmp/canvas_backend.log`
2. **Identify validation error:** What field failed?
3. **Find root cause:**
   - Is field documented in SCHEMA-REFERENCE.md?
   - Is example in COMPONENT-CATALOG.md?
   - Is model in MCP registry?
4. **Fix ALL related files** (use checklist above)
5. **Test again via UI**
6. **Commit synchronized changes**

**Never fix just one file.** Fix the sync.

---

## Communication Protocol

When proposing changes:

```markdown
## Proposed Change
Add `opening_hours` field to SiteConfigModel

## Impact Analysis
- **Code:** New field in src_py/config_models/site.py
- **Docs:** Update SCHEMA-REFERENCE.md
- **Guides:** Add to COMPONENT-CATALOG.md
- **Tests:** Add test_opening_hours_valid()
- **Examples:** Update sample restaurant config
- **MCP:** Auto-included via registry

## Sync Checklist
- [ ] Code updated
- [ ] Docs updated
- [ ] Guides updated
- [ ] Tests updated
- [ ] Examples updated
- [ ] Tested via UI
- [ ] All three validation points pass
```

This ensures everyone understands the full scope.

---

## Real-World Example: Adding Strictness Levels

**Problem discovered (2026-01-28):**
- Backend had `strictness` parameter
- UI sent strictness value (1-3)
- BUT: No documentation explained what it meant
- Result: Claude generated configs ignoring strictness level

**Synchronization fix applied:**

1. **Created documentation:** `STRICTNESS-LEVELS.md` (12KB guide)
   - Defined Level 1 (Basic), Level 2 (Standard), Level 3 (Complete)
   - Documented required fields for each level
   - Added examples for each business type × level combination

2. **Updated MCP server:** Added STRICTNESS-LEVELS to docs index
   - Resource URI: `docs://ai-guide/STRICTNESS-LEVELS`
   - Made accessible to Claude via MCP

3. **Updated backend prompt:** Explicit instructions to read and follow strictness
   - Step 2: "Read docs://ai-guide/STRICTNESS-LEVELS"
   - Added level descriptions inline
   - Listed required fields for Level 3

4. **Tested via UI:** http://localhost:8000
   - Generate at Level 1 → basic fields only
   - Generate at Level 3 → complete Schema.org with type-specific fields

**Result:** System synchronized. Strictness now works as intended.

**Lesson:** Code parameter with no documentation = broken feature. Document everything.

---

## Conclusion

**The system is ONE organism.** Change one part, update all parts. Test through UI, not conversation. Validate at three points. Output pure YAML.

**This is not bureaucracy. This is survival.**

When code, schemas, validators, and AI guides are synchronized, the system works. When they drift, chaos.

**Maintain sync. Always.**
