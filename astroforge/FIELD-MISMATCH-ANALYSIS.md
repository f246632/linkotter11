# Field Mismatch Analysis - Services Page

## 🔍 Executive Summary

**The config files have data, but it's not reaching the API due to field name mismatches.**

This is a **backend/generator issue**, not a frontend visualization problem. The Python code that reads YAML and transforms it into API format is not mapping field names correctly.

---

## ❌ Current State (What We See)

### API Response (Empty):
```json
{
  "id": "seo-hr",
  "type": "seo",
  "fields": {
    "language": "HR",
    "title": "Naše Usluge | TEJL Digital...",
    "meta_description": ""  // ❌ EMPTY
  }
}

{
  "id": "hero-hr",
  "type": "hero",
  "fields": {
    "language": "HR",
    "headline": "",      // ❌ EMPTY
    "subheadline": ""    // ❌ EMPTY
  }
}

{
  "id": "services_grid-hr",
  "type": "services_grid",
  "fields": {
    "language": "HR"
    // ❌ NO OTHER FIELDS
  }
}
```

---

## ✅ YAML Config (Has Data!)

### SEO Section:
```yaml
hr:
  seo:
    title: "Naše Usluge | TEJL Digital - SEO, Web Razvoj i Brendiranje"
    description: "Profesionalne digitalne usluge: SEO optimizacija..."  # ✅ HAS DATA
    keywords:
      - "SEO optimizacija"
      - "web dizajn Zagreb"
      - "digitalni marketing"
```

**Problem:** YAML has `description`, but API expects `meta_description`

---

### Hero Section:
```yaml
sections:
  - type: hero
    title: "Digitalne Usluge za Rast Vašeg Poslovanja"  # ✅ HAS DATA
    subtitle: "Od SEO strategije do kompleksnih web rješenja..."  # ✅ HAS DATA
    cta:
      text: "Zatražite Ponudu"
      url: "/kontakt/"
    cta_secondary:
      text: "Pogledajte Portfolio"
      url: "/portfolio/"
    background_image: "/images/services-hero-bg.jpg"
    overlay_opacity: 0.6
```

**Problem:** YAML has `title` and `subtitle`, but API expects `headline` and `subheadline`

---

### Services Grid Section:
```yaml
- type: services_grid
  title: "Što Nudimo"  # ✅ HAS DATA
  subtitle: "Sveobuhvatna digitalna rješenja prilagođena vašim potrebama"  # ✅ HAS DATA
  services:  # ✅ HAS 4 COMPLETE SERVICES
    - title: "SEO Optimizacija"
      description: "Sveobuhvatna SEO strategija za trajni organski rast..."
      icon: "search"
      features:
        - "Tehnički SEO audit"
        - "Keyword research i strategija"
        - "On-page i off-page optimizacija"
        - "Mjesečni izvještaji i analitika"
      price: "Od 800 EUR/mjesečno"
      cta:
        text: "Saznaj više"
        url: "#seo"

    - title: "Web Dizajn i Razvoj"
      description: "Moderni, brzi i SEO-optimizirani web stranice..."
      icon: "code"
      features: [...]
      price: "Od 3.000 EUR/projekt"
      cta: {...}

    # ... 2 more services
```

**Problem:** Entire `services` array is not being transferred to API

---

### Process Section:
```yaml
- type: process
  title: "Naš Proces Rada"  # ✅ HAS DATA
  subtitle: "Transparentan i strukturiran pristup svakom projektu"  # ✅ HAS DATA
  steps:  # ✅ HAS 4 STEPS
    - title: "Analiza i Strategija"
      description: "Detaljno razumijevanje vaših ciljeva..."
      icon: "chart-line"

    - title: "Planiranje i Dizajn"
      description: "Wireframes, mockupi i detaljni plan izvedbe..."
      icon: "pencil-ruler"

    # ... 2 more steps
```

**Problem:** Entire `steps` array is not being transferred to API

---

### CTA Banner Section:
```yaml
- type: cta_banner
  title: "Spremni za Sljedeći Korak?"  # ✅ HAS DATA
  description: "Razgovarajmo o vašem projektu i kako možemo pomoći..."  # ✅ HAS DATA
  cta:
    text: "Zatražite Besplatnu Konzultaciju"
    url: "/kontakt/"
  background_color: "primary"
```

**Problem:** Fields not being transferred to API

---

## 🔧 Where to Fix

### Backend Files to Check:

1. **`src_py/generator/yaml_reader.py`** (or similar)
   - Functions that parse YAML files
   - Field mapping logic

2. **`src_py/generator/config_transformer.py`** (or similar)
   - Transforms YAML structure to API format
   - Field name transformations

3. **`editor/backend/main.py`**
   - API endpoint: `/api/projects/{project_id}`
   - Check how it processes section data

4. **`src_py/config_models/`**
   - Pydantic models that define expected field names
   - May need to update field names or add aliases

---

## 📋 Field Name Mapping Needed

| Section Type | YAML Field Name | API Expected Name | Status |
|--------------|-----------------|-------------------|--------|
| **seo** | `description` | `meta_description` | ❌ Mismatch |
| **seo** | `title` | `title` | ✅ OK |
| **hero** | `title` | `headline` | ❌ Mismatch |
| **hero** | `subtitle` | `subheadline` | ❌ Mismatch |
| **hero** | `cta` | ? | ❓ Unknown |
| **hero** | `cta_secondary` | ? | ❓ Unknown |
| **hero** | `background_image` | ? | ❓ Unknown |
| **hero** | `overlay_opacity` | ? | ❓ Unknown |
| **services_grid** | `title` | ? | ❓ Unknown |
| **services_grid** | `subtitle` | ? | ❓ Unknown |
| **services_grid** | `services` (array) | ? | ❓ Not transferred |
| **process** | `title` | ? | ❓ Unknown |
| **process** | `subtitle` | ? | ❓ Unknown |
| **process** | `steps` (array) | ? | ❓ Not transferred |
| **cta_banner** | `title` | ? | ❓ Unknown |
| **cta_banner** | `description` | ? | ❓ Unknown |
| **cta_banner** | `cta` | ? | ❓ Unknown |

---

## ✅ JavaScript Errors Fixed

Fixed in `graph-multilang.js`:

1. **`isLanguageFiltered is not defined`**
   - Added URL parameter parsing before usage
   - Lines 119-122

2. **`Cannot access 'aiStatusReady' before initialization`**
   - Moved `aiStatusReady` declaration to top with other state variables
   - Line 53

3. **Empty strings now visible**
   - Empty string values now display as `(empty)` in italic gray
   - Lines 459-479

---

## 🎯 Next Steps

### Immediate (Backend Fix Required):

1. **Find the YAML parser** that reads `config/tejl-agency/pages/services.yaml`
2. **Find the transformer** that converts YAML structure to API format
3. **Add field mapping** to match YAML field names to API expected names
4. **Handle nested structures** (services array, steps array, cta objects)

### Quick Test:

```bash
# Check which Python file reads the YAML
grep -r "def.*parse.*yaml" src_py/

# Check for section field mapping
grep -r "meta_description\|headline\|subheadline" src_py/

# Check API endpoint implementation
grep -A 30 "@app.get.*projects.*project_id" editor/backend/main.py
```

---

## 📝 Verification After Fix

Once backend is fixed, verify:

1. Load services page in visualization: `http://localhost:8000/graph-multilang`
2. Check that all sections show data
3. Verify nested arrays (services, steps) are visible
4. Confirm all fields match YAML content

---

## Summary

**Frontend visualization is working correctly** ✅
- Empty strings now visible as `(empty)`
- All sections, fields, components rendered
- JavaScript errors fixed

**Backend transformation is broken** ❌
- YAML config has complete data
- API returns empty fields
- Field name mismatch between YAML and API
- Nested structures (arrays, objects) not transferred

**This is a Python generator/parser issue, not a UI issue.**
