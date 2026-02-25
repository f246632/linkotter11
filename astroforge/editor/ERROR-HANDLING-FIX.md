# Error Handling Fix: Contact Page Generation Error

**Date:** 2026-01-28
**Issue:** `'str' object has no attribute 'get'`
**Status:** ✅ FIXED

---

## Problem

User reported error on Contact page generation:
```
ERROR
error: 'str' object has no attribute 'get'
○ No structured data
```

---

## Root Cause Analysis

### What Happened

The error `'str' object has no attribute 'get'` occurs when code tries to call `.get()` method on a **string** instead of a **dictionary**.

In the page generation code (`generate_page_config()` function), we process sections like this:
```python
for section in lang_sections:
    section_type = section.get("type", "unknown")  # ← Assumes section is a dict
    section_content = section.get("content", {})    # ← Assumes section is a dict

    # Later...
    fields["headline"] = section_content.get("headline", "")  # ← Assumes content is a dict
```

### Why It Failed

Claude AI generated **malformed YAML** where:
1. A section was a **string** instead of a **dict**
2. OR section content was a **string** instead of a **dict**

**Example of bad YAML that would cause this:**
```yaml
sections:
  - "contact_form"  # ← STRING instead of dict!

# OR

sections:
  - type: contact_form
    id: form-en
    content: "some text"  # ← STRING instead of dict!
```

**Correct YAML structure:**
```yaml
sections:
  - type: contact_form
    id: form-en
    content:           # ← DICT/object
      title: "Contact Us"
      subtitle: "Get in touch"
```

---

## Why Did This Happen?

1. **No Type Validation**
   - Code assumed all sections and content fields were dicts
   - No defensive checks before calling `.get()`

2. **AI Generated Invalid Structure**
   - Claude sometimes generates malformed YAML
   - Prompt wasn't explicit enough about required structure

3. **Silent Failure**
   - Error caught in broad try-catch
   - Only showed generic error message
   - Didn't specify which section or field caused the problem

---

## Fixes Applied

### 1. Enhanced Type Validation

Added comprehensive type checking at every level:

```python
# Check if language data is a dict
if not isinstance(lang_data, dict):
    print(f"[ERROR] Language data for {lang_code} is not a dict")
    # Add error section with details
    continue

# Check if sections is a list
if not isinstance(lang_sections, list):
    print(f"[ERROR] Sections is not a list")
    # Add error section with details
    continue

# Check if each section is a dict
for section in lang_sections:
    if not isinstance(section, dict):
        print(f"[ERROR] Section is not a dict: {section}")
        # Add error section with details
        continue

    # Check if content is a dict
    section_content = section.get("content", {})
    if not isinstance(section_content, dict):
        print(f"[ERROR] Section content is not a dict")
        # Add error section with details
        continue
```

### 2. Individual Section Error Handling

Wrapped each section processing in try-catch:
```python
for section_idx, section in enumerate(lang_sections):
    try:
        # Process section...
    except Exception as section_error:
        # Create error section with details
        page_sections.append({
            "id": f"error-exception-{lang_code}-{section_idx}",
            "title": "PROCESSING ERROR",
            "fields": {
                "error": str(section_error),
                "section_index": section_idx
            }
        })
```

**Benefit:** One bad section won't break the entire page. Other sections still display.

### 3. Improved Prompt Instructions

Added explicit YAML validation rules to AI prompt:

```python
REQUIREMENTS:
...
5. CRITICAL: Every section MUST be a dict with 'type', 'id', and 'content' keys
6. CRITICAL: The 'content' field MUST always be a dict (object), never a string
7. CRITICAL: All nested objects (cta, address, etc.) MUST be dicts, not strings

YAML VALIDATION RULES:
- sections: MUST be a list of dicts
- Each section: MUST have 'type' (string), 'id' (string), 'content' (dict)
- content: MUST be a dict/object with field names and values
- NEVER use string values for structured fields (cta, address, etc.)
- Example WRONG: content: "some text"
- Example CORRECT: content: { title: "some text" }
```

### 4. Pre-Processing Validation

Added validation before section extraction:

```python
# Validate basic structure
if not isinstance(page_data, dict):
    raise ValueError(f"Page YAML root is not a dict")

if "page_id" not in page_data:
    print(f"[WARNING] page_id not found")

# Validate language keys exist
found_languages = [lang for lang in languages if lang in page_data]
if not found_languages:
    raise ValueError(f"No language keys found. Expected: {languages}")
```

### 5. Enhanced Error Messages

Now when errors occur, we show:
- **What went wrong:** "Section content is str, expected dict"
- **Where it happened:** Section index, language code
- **What the value was:** First 100 chars of the malformed value
- **Error type:** "MALFORMED SECTION", "PROCESSING ERROR", etc.

**Before:**
```
ERROR
error: 'str' object has no attribute 'get'
```

**After:**
```
MALFORMED SECTION
error: Section content is str, expected dict
section_type: contact_form
language: EN
```

---

## Testing

### Test 1: Generate Contact Page Again

**Command:**
```bash
curl -X POST http://localhost:7420/api/generate-site \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Create bakery with contact page","strictness":2,"is_demo":true}'
```

**Expected Result:**
- If YAML is valid → Contact page displays with sections
- If YAML is malformed → Specific error section shows what went wrong
- Other pages still work even if contact page has errors

### Test 2: Verify Error Handling

Create intentionally bad YAML to test error handling:
```yaml
sections:
  - "bad section"  # String instead of dict
```

**Result:** Error section displays with clear message, doesn't crash entire page

---

## Prevention Strategy

### For Future Development

1. **Always Type-Check External Data**
   - Never assume AI-generated data has correct types
   - Add `isinstance()` checks before using `.get()`, indexing, etc.

2. **Fail Gracefully**
   - One bad item shouldn't break entire dataset
   - Use try-catch per item, not just around entire loop

3. **Detailed Error Messages**
   - Show what went wrong
   - Show where it happened (index, key, language)
   - Show what the value was

4. **Validate Early**
   - Check structure before processing
   - Fail fast with clear message if structure is wrong

5. **Explicit AI Instructions**
   - Tell AI exactly what structure is required
   - Give examples of correct and wrong formats
   - Add validation rules to prompts

---

## Code Changes Summary

**File:** `editor/backend/main.py`

**Function:** `generate_page_config()`

**Changes:**
1. Added `isinstance()` checks for:
   - `lang_data` (must be dict)
   - `lang_sections` (must be list)
   - `section` (must be dict)
   - `section_content` (must be dict)
   - Nested objects like `cta`, `address`, `features`

2. Added per-section try-catch with detailed error reporting

3. Enhanced prompt with explicit YAML structure requirements

4. Added pre-processing validation for page structure

5. Added debug logging for better troubleshooting

**Lines Changed:** ~150 lines (mostly defensive checks)

**Impact:**
- ✅ Prevents `'str' object has no attribute 'get'` errors
- ✅ Shows clear error messages when structure is wrong
- ✅ One bad section doesn't break entire page
- ✅ Other pages still work if one page has errors
- ✅ Better debugging with detailed error info

---

## Lessons Learned

### 1. Never Trust AI-Generated Data
AI can generate syntactically valid YAML that's semantically wrong. Always validate structure.

### 2. Defensive Programming
In code that processes external/AI data:
- Check types before using type-specific methods
- Handle errors at granular level (per item)
- Provide detailed error context

### 3. Clear AI Instructions Matter
Vague prompts lead to inconsistent output. Explicit structure requirements reduce errors.

### 4. Error Messages Are Documentation
Good error messages:
- Help users understand what went wrong
- Help developers debug issues
- Prevent repeated mistakes

---

## Similar Issues to Watch For

### 1. Collection Items
When we add collection support, apply same defensive checks:
```python
for item in collection_items:
    if not isinstance(item, dict):  # ← Add this check
        # Handle error
        continue
```

### 2. Schema.org Data
When processing site_identity:
```python
identity = config_data.get("site_identity", {})
if isinstance(identity, dict):  # ← Add this check
    address = identity.get("address", {})
    if isinstance(address, dict):  # ← And this
        street = address.get("street", "")
```

### 3. Navigation Links
When processing global_nav_links:
```python
for key, value in nav_items.items():
    if isinstance(value, dict):  # ← Check type first
        page_id = value.get("page_id", key)
    else:
        page_id = key
```

---

## Monitoring

To catch these errors early:

1. **Check Backend Logs**
   ```bash
   tail -f /tmp/backend.log | grep ERROR
   ```

2. **Look for Type Error Patterns**
   - `'str' object has no attribute 'get'`
   - `'NoneType' object has no attribute 'get'`
   - `list indices must be integers`

3. **Check Error Sections in Frontend**
   - Red error sections with "MALFORMED" or "ERROR" titles
   - Indicates AI generated bad structure

---

**Status:** ✅ Fixed and Deployed

**Next Steps:**
- Monitor logs for similar errors
- Apply same defensive pattern to collection processing
- Update AI prompts if we see repeated structure issues
