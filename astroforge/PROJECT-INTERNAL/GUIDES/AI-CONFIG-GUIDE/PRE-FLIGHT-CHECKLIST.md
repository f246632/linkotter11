# Pre-Flight Checklist for AI Config Generation

**Status:** MANDATORY for all AI-generated configurations
**Applies to:** Site config generation at all strictness levels
**Enforcement:** Server-side validation rejects incomplete configs

---

## Purpose

This checklist ensures that AI-generated YAML configurations meet **ALL** structured data requirements before being returned to the user. It serves as the final validation gate before output.

---

## When to Use This Checklist

**ALWAYS** - before outputting ANY site_config.yaml or page config YAML.

The AI MUST mentally (or programmatically) verify each item on this checklist before claiming the configuration is complete.

---

## Checklist by Strictness Level

### Strictness 1 (Basic) - Minimum Viable

✅ **Site Config Validation**
- [ ] `project_name` is present and non-empty
- [ ] `site_domain` is a valid URL
- [ ] `site_name` is present
- [ ] At least 1 language is configured
- [ ] `site_identity.type` matches business type
- [ ] `site_identity.name` is present
- [ ] `site_identity.contact_point` has at least telephone OR email

✅ **Page Validation**
- [ ] At least 1 page exists (typically "home")
- [ ] Each page has at least 1 section
- [ ] All section types are valid (exist in COMPONENT-CATALOG)

✅ **Schema Coverage**
- [ ] At least 50% of required_schemas are satisfied
- [ ] Basic contact information is present

---

### Strictness 2 (Standard) - Good SEO

**All Strictness 1 requirements PLUS:**

✅ **Site Config Validation**
- [ ] `site_identity.address` is complete (street, city, postal_code, country)
- [ ] `site_identity.contact_point` has BOTH telephone AND email
- [ ] `site_identity.geo` has latitude and longitude (for local businesses)
- [ ] `site_identity.opening_hours` is present (for local businesses)

✅ **Page Validation**
- [ ] Home page exists with recommended sections for business type
- [ ] Contact page exists with contact information sections
- [ ] Each page has SEO metadata (title, description)

✅ **Schema Coverage**
- [ ] At least 70% of required_schemas are satisfied
- [ ] Core business schemas are present (Product, Service, Menu, etc.)

---

### Strictness 3 (Complete) - Maximum Schema.org

**All Strictness 1 + 2 requirements PLUS:**

✅ **Site Config Validation**
- [ ] `site_identity` has ALL recommended fields filled
- [ ] `site_identity.aggregateRating` is present (if applicable)
- [ ] `site_identity.priceRange` is present (for businesses)
- [ ] `social_profiles` has at least 2 platforms configured

✅ **Page Validation**
- [ ] ALL required pages for business type exist (home, about, contact, services/menu/products)
- [ ] Each page has ALL required_sections per business type
- [ ] Every section has complete, realistic content (no placeholders)

✅ **Schema Coverage** (CRITICAL)
- [ ] **100% of required_schemas MUST be satisfied**
- [ ] Every required section type is present on appropriate pages
- [ ] No missing structured data opportunities

✅ **Mandatory Tool Calls**
- [ ] Did I query `config://validation/requirements/{business_type}/{strictness}`?
- [ ] Did I query `config://structured-data/section-schema-map`?
- [ ] Did I validate with `validate_yaml_config` tool?
- [ ] Did structured data coverage reach 100%?

---

## Validation Workflow

### Pre-Generation (Before Writing YAML)

```mermaid
graph TD
    A[Receive User Request] --> B[Extract Business Type]
    B --> C[Query config://validation/requirements/{type}/{level}]
    C --> D[Store required_schemas in memory]
    D --> E[Query config://structured-data/section-schema-map]
    E --> F[Plan which sections to include]
    F --> G{Coverage >= required?}
    G -->|No| H[Add more sections]
    H --> F
    G -->|Yes| I[Proceed to generation]
```

### During Generation

```mermaid
graph TD
    A[Generate site_identity fields] --> B{All required fields present?}
    B -->|No| C[Add missing fields]
    C --> A
    B -->|Yes| D[Generate pages]
    D --> E[Generate sections for each page]
    E --> F{All required sections present?}
    F -->|No| G[Add missing sections]
    G --> E
    F -->|Yes| H[Generate section content]
```

### Post-Generation (Before Output)

```mermaid
graph TD
    A[YAML Generation Complete] --> B[Run Pre-Flight Checklist]
    B --> C{All checks pass?}
    C -->|No| D[Identify failures]
    D --> E[Fix issues]
    E --> B
    C -->|Yes| F[Validate with validate_yaml_config tool]
    F --> G{Pydantic validation pass?}
    G -->|No| H[Fix validation errors]
    H --> F
    G -->|Yes| I[Output YAML]
```

---

## Example Checklist Execution (Strictness 3, Bakery)

### Step 1: Query Requirements

```
MCP Query: config://validation/requirements/bakery/3

Response:
{
  "required_schemas": [
    "LocalBusiness.address",
    "LocalBusiness.telephone",
    "LocalBusiness.email",
    "OpeningHoursSpecification",
    "GeoCoordinates",
    "Product",
    "Review",
    "ImageGallery",
    "WebPage.headline",
    "WebPageElement"
  ],
  "required_sections_by_page": {
    "home": ["hero", "product_showcase", "hours_display", "testimonial_slider", "contact_details", "map_embed", "image_gallery"],
    "about": ["page_header", "intro_section", "feature_grid", "team_showcase", "testimonial_slider"],
    "contact": ["page_header", "contact_form", "contact_details", "hours_display", "map_embed"]
  }
}
```

### Step 2: Generate Config

```yaml
# Ensure site_identity has:
site_identity:
  type: Bakery
  name: Sweet Dreams Bakery
  description: Artisan bakery...
  address:  # ✓ Satisfies LocalBusiness.address
    streetAddress: 123 Main St
    addressLocality: Portland
    addressRegion: OR
    postalCode: 97201
    addressCountry: US
  contact_point:  # ✓ Satisfies LocalBusiness.telephone, email
    telephone: +1-503-555-1234
    email: info@sweetdreams.com
  geo:  # ✓ Satisfies GeoCoordinates
    latitude: 45.5152
    longitude: -122.6784
  opening_hours:  # ✓ Satisfies OpeningHoursSpecification
    monday: 07:00-19:00
    tuesday: 07:00-19:00
    # ...
```

### Step 3: Generate Pages with Required Sections

```yaml
# Home page MUST have ALL required sections
home_en:
  sections:
    - type: hero              # ✓ Provides WebPageElement, WebPage.mainEntity
    - type: product_showcase  # ✓ Provides Product, Offer
    - type: hours_display     # ✓ Provides OpeningHoursSpecification
    - type: testimonial_slider  # ✓ Provides Review
    - type: contact_details   # ✓ Provides LocalBusiness.address, telephone, email
    - type: map_embed         # ✓ Provides GeoCoordinates
    - type: image_gallery     # ✓ Provides ImageGallery, ImageObject
```

### Step 4: Run Pre-Flight Checklist

```
✓ site_identity.type = Bakery
✓ site_identity.address complete
✓ site_identity.contact_point has telephone AND email
✓ site_identity.geo present
✓ site_identity.opening_hours present
✓ Home page has ALL 7 required sections
✓ About page has ALL 5 required sections
✓ Contact page has ALL 5 required sections
✓ All required_schemas satisfied (10/10 = 100%)
✓ Validated with validate_yaml_config tool
✓ Output is pure YAML
```

**Result:** ✅ PASS - Output YAML

---

## Common Failures and Fixes

### Failure: "Missing required schema: OpeningHoursSpecification"

**Fix:** Add `hours_display` section to home page or contact page.

```yaml
- type: hours_display
  id: hours-en
  content:
    title: Visit Us
    hours:
      - day_of_week: Monday
        opens: "07:00"
        closes: "19:00"
```

### Failure: "Missing required schema: GeoCoordinates"

**Fix:** Add `map_embed` section to contact page.

```yaml
- type: map_embed
  id: map-en
  content:
    latitude: 45.5152
    longitude: -122.6784
    zoom: 15
```

### Failure: "Page 'home' missing required section: product_showcase"

**Fix:** Add `product_showcase` section to home page.

```yaml
- type: product_showcase
  id: products-en
  content:
    title: Our Signature Products
    subtitle: Baked fresh daily
    products:
      - name: Sourdough Bread
        description: Traditional...
        price: 6.50
        image_src: /images/sourdough.jpg
```

### Failure: "Coverage 75% < required 100% for strictness 3"

**Fix:** Identify missing schemas and add sections that provide them.

```bash
Missing: ["ImageGallery", "Review"]

Add to home page:
- image_gallery (provides ImageGallery, ImageObject)
- testimonial_slider (provides Review, AggregateRating)
```

---

## Enforcement

### Client-Side (AI Prompt)

The AI prompt includes this checklist and instructs the AI to verify each item before outputting YAML.

### Server-Side (API Validation)

The `/api/generate-site` endpoint runs `validate_structured_data_coverage()` after generation:

- **Strictness 1:** Warns if coverage < 50%
- **Strictness 2:** Warns if coverage < 70%
- **Strictness 3:** **REJECTS** output if coverage < 100% (HTTP 400)

---

## Best Practices for AI

1. **Query Requirements FIRST**
   - Always start by querying `config://validation/requirements/{business_type}/{strictness}`
   - Store the response in memory for reference

2. **Plan Section Selection**
   - Use required_sections_by_page as your baseline
   - Check section-schema-map to understand what each section provides
   - Add sections strategically to satisfy missing schemas

3. **Validate Before Output**
   - Run mental checklist verification
   - Call validate_yaml_config tool
   - Only output if ALL checks pass

4. **Fix Issues Proactively**
   - If checklist item fails, FIX IT before proceeding
   - Don't output incomplete configs and hope they pass

---

## Related Documentation

- [STRICTNESS-LEVELS.md](./STRICTNESS-LEVELS.md) - Detailed strictness requirements
- [COMPONENT-CATALOG.md](./COMPONENT-CATALOG.md) - All available section types
- [SCHEMA-REFERENCE.md](./SCHEMA-REFERENCE.md) - Schema.org type reference
- [BUSINESS-TYPE-RULES.md](./BUSINESS-TYPE-RULES.md) - Per-business-type requirements

---

**Last Updated:** 2026-01-28
**Version:** 1.0.0
**Status:** Active - Enforced on all AI generations
