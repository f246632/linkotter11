# Phase 2: Full Page Content Generation

## Current State

**What works now:**
- ✅ AI generates `site_config.yaml` with Schema.org data
- ✅ AI extracts page IDs from `global_nav_links`
- ✅ Visualizer shows config + basic page metadata
- ✅ MCP server exposes COMPONENT-CATALOG

**What's missing:**
- ❌ AI doesn't generate page sections
- ❌ Pages shown with no content (just metadata)
- ❌ No visualization of structured data from sections

---

## What We Need to Do

### 1. Extend AI Prompt to Generate Page YAMLs

Currently AI generates:
```yaml
# site_config.yaml
project_name: "sweet_dreams"
global_nav_links:
  en:
    home: "Home"
    about: "About Us"
# ...
```

**New requirement:** AI should also generate page configs like:
```yaml
# pages/home.yaml
page_id: "home"

en:
  slug: ""
  seo:
    title: "Sweet Dreams Bakery | Fresh Bread Daily"
    meta_description: "Croatian bakery in Zagreb..."

  sections:
    - type: "hero"                    # ← Section from COMPONENT-CATALOG
      id: "hero-en"
      content:
        variant: "full_width_image"
        headline: "Fresh Bread Every Morning"
        subheadline: "Traditional Croatian Bakery"
        image_src: "/images/hero-bakery.jpg"
        cta:
          text: "See Our Menu"
          url: "/menu"

    - type: "feature_grid"            # ← Another section
      id: "features-en"
      content:
        title: "Why Choose Us"
        features:
          - name: "Fresh Daily"
            description: "Baked every morning"
            icon: "🥖"
          - name: "Traditional Recipes"
            description: "Family recipes since 1985"
            icon: "👨‍🍳"

    - type: "contact_details"         # ← Section with structured data
      id: "contact-en"
      content:
        address:
          street: "Ilica 123"
          city: "Zagreb"
          postal_code: "10000"
          country: "Croatia"
        phone: "+385 1 234 5678"
        email: "info@sweetdreams.hr"
        # This section contributes LocalBusiness.address to page head

hr:
  slug: "pocetna"
  # ... Croatian translations
  sections:
    - type: "hero"
      id: "hero-hr"
      content:
        headline: "Svježi Kruh Svako Jutro"
        # ...
```

---

### 2. AI Needs to Know

**Already available via MCP:**
- ✅ COMPONENT-CATALOG.md - All available section types
- ✅ SCHEMA-REFERENCE.md - Section content models

**What AI needs to learn:**
1. **Read COMPONENT-CATALOG** to see available sections (hero, feature_grid, contact_form, etc.)
2. **Choose appropriate sections** for each page based on:
   - Page purpose (home = hero + features, about = intro + timeline, contact = form + map)
   - Business type (bakery = menu_display, agency = service_grid, restaurant = menu_display + hours)
3. **Generate content for each section** using section-specific content models
4. **Label sections properly** with meaningful IDs (e.g., `hero-en`, `services-hr`)
5. **Understand structured data** - which sections contribute to page Schema.org

---

### 3. Backend Changes Needed

**File:** `editor/backend/main.py`

**Current flow:**
```python
# generate_site()
1. Generate site_config.yaml
2. Extract page IDs from navigation
3. Return basic page metadata
```

**New flow:**
```python
# generate_site()
1. Generate site_config.yaml
2. Extract page IDs from navigation
3. FOR EACH page:
   a. Generate page YAML with sections
   b. Validate page config
   c. Extract sections structure
4. Return full page data with sections
```

**New helper function needed:**
```python
async def generate_page_config(
    page_id: str,
    page_name: str,
    languages: list[str],
    business_type: str,
    strictness: int
) -> dict:
    """Generate a complete page config with sections.

    Args:
        page_id: Page identifier (home, about, contact, etc.)
        page_name: Display name
        languages: List of language codes
        business_type: Type of business (bakery, agency, restaurant)
        strictness: Schema.org strictness level

    Returns:
        dict with:
          - page_id
          - name
          - path
          - languages
          - structure:
              sections: [
                {
                  id: "section-id",
                  title: "SECTION TYPE",
                  color: "#HEX",
                  type: "hero",
                  structured_data: ["LocalBusiness.address", "..."]
                  fields: {
                    headline: "...",
                    subheadline: "...",
                    ...
                  }
                }
              ]
    """

    prompt = f"""Generate a page config YAML for ASTROFORGE framework.

PAGE INFO:
- Page ID: {page_id}
- Page Name: {page_name}
- Languages: {", ".join(languages)}
- Business Type: {business_type}

REQUIREMENTS:
1. Query docs://ai-guide/COMPONENT-CATALOG to see available sections
2. Choose 3-6 appropriate sections for this page type
3. Generate realistic content for each section
4. For each language, translate section content
5. Return pure YAML (no markdown blocks)

SECTIONS TO INCLUDE:
- Home page: hero, feature_grid, testimonial_slider, call_to_action_banner
- About page: page_header, intro_section, timeline, team_grid
- Contact page: page_header, contact_form, contact_details, map_embed
- Services page: page_header, service_grid, pricing_cards, call_to_action_banner
- Menu page (for restaurants/bakeries): page_header, menu_display, hours_display

STRUCTURED DATA:
Some sections contribute to page Schema.org:
- contact_details → LocalBusiness.address, ContactPoint
- hours_display → OpeningHoursSpecification
- menu_display → hasMenu
- pricing_cards → offers

Output pure YAML page config."""

    # Generate page YAML via Claude
    page_yaml = claude_daemon.generate_config(prompt, timeout=120)

    # Parse and validate
    page_data = yaml.safe_load(page_yaml)

    # Extract sections structure for visualization
    sections = []
    for lang_code in languages:
        if lang_code in page_data:
            lang_sections = page_data[lang_code].get("sections", [])
            for section in lang_sections:
                sections.append({
                    "id": section.get("id"),
                    "title": section.get("type", "").upper().replace("_", " "),
                    "color": get_section_color(section.get("type")),
                    "type": section.get("type"),
                    "fields": section.get("content", {}),
                    "structured_data": get_structured_data_for_section(section.get("type"))
                })

    return {
        "page_id": page_id,
        "name": page_name,
        "path": f"/{page_id}" if page_id != "home" else "/",
        "languages": languages,
        "structure": {
            "sections": sections
        }
    }
```

---

### 4. Frontend Visualization Changes

**Current:** Each page node shows basic metadata.

**New:** Each page node shows:
```
┌────────────────────────────────────┐
│ HOME PAGE                          │
│ page_id: home                      │
├────────────────────────────────────┤
│ ├── [PURPLE] HERO SECTION          │
│ │   headline: "Fresh Bread Daily"  │
│ │   cta: "See Our Menu"            │
│ │   ✓ No structured data           │
│                                    │
│ ├── [GREEN] FEATURE GRID           │
│ │   title: "Why Choose Us"         │
│ │   features: 3 items              │
│ │   ✓ No structured data           │
│                                    │
│ ├── [BLUE] CONTACT DETAILS         │
│ │   address: "Ilica 123, Zagreb"   │
│ │   phone: "+385 1 234 5678"       │
│ │   ✓ Provides: LocalBusiness.address
│ │   ✓ Provides: LocalBusiness.contactPoint
│                                    │
│ ├── [ORANGE] CTA BANNER            │
│ │   headline: "Visit Us Today"     │
│ │   cta: "Get Directions"          │
│ │   ✓ No structured data           │
└────────────────────────────────────┘
```

**Changes needed in `site-builder.js`:**
- Update `createSectionBlock()` to show section type and structured data badges
- Add structured data indicators (✓ Provides: ...)

---

### 5. Color Coding for Section Types

Add section type colors:
```javascript
function get_section_color(section_type) {
    const colors = {
        // Hero & Intro
        "hero": "#9B59B6",           // Purple
        "intro_section": "#8E44AD",  // Dark purple

        // Content
        "rich_text_content": "#3498DB", // Blue
        "feature_grid": "#2ECC71",      // Green
        "timeline": "#16A085",          // Teal

        // Contact
        "contact_form": "#E74C3C",      // Red
        "contact_details": "#C0392B",   // Dark red
        "map_embed": "#D35400",         // Orange

        // Commerce
        "pricing_cards": "#F39C12",     // Yellow
        "product_showcase": "#F1C40F",  // Light yellow
        "menu_display": "#E67E22",      // Orange

        // Navigation
        "breadcrumbs": "#95A5A6",       // Gray
        "page_header": "#7F8C8D",       // Dark gray

        // Default
        "default": "#34495E"            // Navy
    };

    return colors[section_type] || colors["default"];
}
```

---

### 6. Structured Data Mapping

Define which sections contribute to page Schema.org:

```python
SECTION_STRUCTURED_DATA = {
    "contact_details": [
        "LocalBusiness.address",
        "LocalBusiness.telephone",
        "LocalBusiness.email",
        "ContactPoint"
    ],
    "hours_display": [
        "LocalBusiness.openingHoursSpecification"
    ],
    "menu_display": [
        "FoodEstablishment.hasMenu"
    ],
    "pricing_cards": [
        "Product.offers",
        "Service.offers"
    ],
    "testimonial_slider": [
        "Organization.review",
        "LocalBusiness.review"
    ],
    "event_listing": [
        "Event"
    ],
    "course_listing": [
        "Course"
    ],
    "job_listing": [
        "JobPosting"
    ],
    # Most sections don't contribute
    "hero": [],
    "feature_grid": [],
    "call_to_action_banner": [],
    # ...
}
```

---

## Implementation Steps

### Step 1: Update MCP Documentation (If Needed)
- ✅ COMPONENT-CATALOG already exposed
- ✅ Section models in SCHEMA-REFERENCE
- ✅ No changes needed

### Step 2: Update Backend Prompt
- [ ] Add instruction to generate pages with sections
- [ ] Add reference to COMPONENT-CATALOG
- [ ] Add page-type → sections mapping guide

### Step 3: Implement `generate_page_config()`
- [ ] Create function to generate single page YAML
- [ ] Add section extraction logic
- [ ] Add structured data mapping

### Step 4: Update `generate_site()` Endpoint
- [ ] Loop through extracted pages
- [ ] Generate full config for each page
- [ ] Return pages with sections structure

### Step 5: Update Frontend Visualization
- [ ] Add section block rendering in nodes
- [ ] Add section type colors
- [ ] Add structured data badges
- [ ] Test with multi-section pages

### Step 6: Test End-to-End
- [ ] Generate bakery website with 3 pages
- [ ] Verify sections appear in visualization
- [ ] Verify structured data badges show correctly
- [ ] Verify multilingual section content

---

## Expected Result

After implementation, when user prompts:
> "Create a Croatian bakery website called Sweet Dreams in Zagreb with home, about, and menu pages"

System will:
1. Generate `site_config.yaml` with Schema.org
2. Generate `pages/home.yaml` with 4-5 sections
3. Generate `pages/about.yaml` with 3-4 sections
4. Generate `pages/menu.yaml` with 2-3 sections
5. Visualize all pages with their sections visible
6. Show which sections provide structured data

User sees complete site structure in canvas with all content visible.

---

## Questions to Answer

1. **Should AI generate all pages at once or one-by-one?**
   - One-by-one = slower but more reliable
   - All at once = faster but needs careful parsing

2. **How many sections per page?**
   - Minimum: 2 (page_header + content)
   - Typical: 3-5
   - Maximum: 8 (for complex pages)

3. **Should sections be language-specific or shared?**
   - Currently: Each language has its own sections list
   - Each section gets translated content per language

4. **Collection support?**
   - Phase 2: Pages only
   - Phase 3: Collections (show collection definition + items)

---

**Status:** Ready to implement
**Estimated Time:** 4-6 hours
**Priority:** HIGH (this is the core feature)
