# Business Type Requirements

**Status:** Active - Enforced via validation
**Last Updated:** 2026-01-28

---

## Purpose

This document specifies the **Schema.org requirements** for each business type at different strictness levels. Use this as a reference when generating configs to ensure complete structured data coverage.

---

## How to Use This Document

1. **Identify Business Type** - Extract from user request (bakery, restaurant, agency, etc.)
2. **Check Strictness Level** - User specifies 1 (basic), 2 (standard), or 3 (complete)
3. **Look Up Requirements** - Find the business type section below
4. **Apply Rules** - Include ALL required schemas and sections for that strictness level

---

## Bakery

**Primary Schema Type:** `Bakery` (extends `FoodEstablishment`, `LocalBusiness`)

### Strictness 1 (Basic)

**Required Schemas:**
- `LocalBusiness.address`
- `LocalBusiness.telephone`

**Required Sections:**
- **Home:** `hero`, `contact_details`

**Coverage:** 50%+ of relevant schemas

### Strictness 2 (Standard)

**Required Schemas (cumulative):**
- All from Level 1, plus:
- `LocalBusiness.email`
- `OpeningHoursSpecification`
- `GeoCoordinates`

**Required Sections:**
- **Home:** `hero`, `product_showcase`, `hours_display`, `contact_details`, `map_embed`
- **About:** `page_header`, `intro_section`, `feature_grid`
- **Contact:** `page_header`, `contact_details`, `hours_display`, `map_embed`

**Coverage:** 70%+ of relevant schemas

### Strictness 3 (Complete)

**Required Schemas (cumulative):**
- All from Levels 1-2, plus:
- `Product`
- `Review`
- `ImageGallery`
- `WebPage.headline`
- `WebPageElement`

**Required Sections:**
- **Home:** `hero`, `product_showcase`, `hours_display`, `testimonial_slider`, `contact_details`, `map_embed`, `image_gallery`
- **About:** `page_header`, `intro_section`, `feature_grid`, `team_showcase`, `testimonial_slider`
- **Contact:** `page_header`, `contact_form`, `contact_details`, `hours_display`, `map_embed`
- **Menu** (if exists): `page_header`, `product_showcase`, `hours_display`, `testimonial_slider`

**Coverage:** 100% (ALL relevant schemas MUST be satisfied)

---

## Restaurant

**Primary Schema Type:** `Restaurant` (extends `FoodEstablishment`, `LocalBusiness`)

### Strictness 1 (Basic)

**Required Schemas:**
- `LocalBusiness.address`
- `LocalBusiness.telephone`

**Required Sections:**
- **Home:** `hero`, `contact_details`

### Strictness 2 (Standard)

**Required Schemas:**
- All from Level 1, plus:
- `FoodEstablishment.hasMenu`
- `OpeningHoursSpecification`
- `GeoCoordinates`

**Required Sections:**
- **Home:** `hero`, `menu_display`, `hours_display`, `contact_details`, `map_embed`
- **Menu:** `page_header`, `menu_display`, `hours_display`
- **Contact:** `page_header`, `contact_details`, `hours_display`, `map_embed`

### Strictness 3 (Complete)

**Required Schemas:**
- All from Levels 1-2, plus:
- `LocalBusiness.email`
- `Menu`
- `Review`
- `WebPage.headline`
- `WebPageElement`

**Required Sections:**
- **Home:** `hero`, `menu_display`, `hours_display`, `testimonial_slider`, `contact_details`, `map_embed`
- **Menu:** `page_header`, `menu_display`, `hours_display`, `testimonial_slider`
- **Contact:** `page_header`, `contact_form`, `contact_details`, `hours_display`, `map_embed`

**Coverage:** 100%

---

## Cafe (Coffee Shop)

**Primary Schema Type:** `CafeOrCoffeeShop` (extends `FoodEstablishment`, `LocalBusiness`)

### Strictness 1 (Basic)

**Required Schemas:**
- `LocalBusiness.address`
- `LocalBusiness.telephone`

**Required Sections:**
- **Home:** `hero`, `contact_details`

### Strictness 2 (Standard)

**Required Schemas:**
- All from Level 1, plus:
- `OpeningHoursSpecification`
- `GeoCoordinates`
- `Menu`

**Required Sections:**
- **Home:** `hero`, `menu_display`, `hours_display`, `contact_details`, `map_embed`

### Strictness 3 (Complete)

**Required Schemas:**
- All from Levels 1-2, plus:
- `LocalBusiness.email`
- `Review`
- `ImageGallery`
- `WebPage.headline`

**Required Sections:**
- **Home:** `hero`, `menu_display`, `hours_display`, `image_gallery`, `testimonial_slider`, `contact_details`, `map_embed`

**Coverage:** 100%

---

## Agency (Digital Agency / Professional Services)

**Primary Schema Type:** `ProfessionalService` (extends `Organization`)

### Strictness 1 (Basic)

**Required Schemas:**
- `Organization`
- `ContactPoint`

**Required Sections:**
- **Home:** `hero`, `service_grid`

### Strictness 2 (Standard)

**Required Schemas:**
- All from Level 1, plus:
- `Service`
- `ItemList`

**Required Sections:**
- **Home:** `hero`, `service_grid`, `feature_grid`, `contact_details`
- **Services:** `page_header`, `service_grid`, `pricing_cards`
- **About:** `page_header`, `intro_section`, `team_showcase`

### Strictness 3 (Complete)

**Required Schemas:**
- All from Levels 1-2, plus:
- `Person`
- `Review`
- `WebPage.headline`
- `WebPageElement`

**Required Sections:**
- **Home:** `hero`, `service_grid`, `feature_grid`, `team_showcase`, `testimonial_slider`, `contact_details`
- **Services:** `page_header`, `service_grid`, `pricing_cards`, `testimonial_slider`
- **About:** `page_header`, `intro_section`, `team_showcase`, `timeline`, `testimonial_slider`

**Coverage:** 100%

---

## Hotel (Accommodation)

**Primary Schema Type:** `Hotel` (extends `LodgingBusiness`, `LocalBusiness`)

### Strictness 1 (Basic)

**Required Schemas:**
- `LocalBusiness.address`
- `LocalBusiness.telephone`

**Required Sections:**
- **Home:** `hero`, `contact_details`

### Strictness 2 (Standard)

**Required Schemas:**
- All from Level 1, plus:
- `GeoCoordinates`
- `Review`

**Required Sections:**
- **Home:** `hero`, `image_gallery`, `testimonial_slider`, `contact_details`, `map_embed`

### Strictness 3 (Complete)

**Required Schemas:**
- All from Levels 1-2, plus:
- `LocalBusiness.email`
- `ImageGallery`
- `WebPage.headline`
- `Service`

**Required Sections:**
- **Home:** `hero`, `service_grid`, `image_gallery`, `testimonial_slider`, `contact_details`, `map_embed`

**Coverage:** 100%

---

## Store (Retail)

**Primary Schema Type:** `Store` (extends `LocalBusiness`)

### Strictness 1 (Basic)

**Required Schemas:**
- `LocalBusiness.address`
- `Product`

**Required Sections:**
- **Home:** `hero`, `product_showcase`

### Strictness 2 (Standard)

**Required Schemas:**
- All from Level 1, plus:
- `LocalBusiness.telephone`
- `Offer`
- `OpeningHoursSpecification`

**Required Sections:**
- **Home:** `hero`, `product_showcase`, `hours_display`, `contact_details`
- **Products:** `page_header`, `product_showcase`

### Strictness 3 (Complete)

**Required Schemas:**
- All from Levels 1-2, plus:
- `LocalBusiness.email`
- `GeoCoordinates`
- `Review`
- `WebPage.headline`

**Required Sections:**
- **Home:** `hero`, `product_showcase`, `feature_grid`, `hours_display`, `testimonial_slider`, `contact_details`, `map_embed`
- **Products:** `page_header`, `product_showcase`, `testimonial_slider`

**Coverage:** 100%

---

## Generic Business (Fallback)

**Primary Schema Type:** `LocalBusiness`

Used when business type is unknown or doesn't match above categories.

### Strictness 1 (Basic)

**Required Schemas:**
- `LocalBusiness.address`
- `ContactPoint`

**Required Sections:**
- **Home:** `hero`, `contact_details`

### Strictness 2 (Standard)

**Required Schemas:**
- All from Level 1, plus:
- `LocalBusiness.telephone`
- `GeoCoordinates`

**Required Sections:**
- **Home:** `hero`, `feature_grid`, `contact_details`, `map_embed`

### Strictness 3 (Complete)

**Required Schemas:**
- All from Levels 1-2, plus:
- `LocalBusiness.email`
- `OpeningHoursSpecification`
- `WebPage.headline`

**Required Sections:**
- **Home:** `hero`, `feature_grid`, `hours_display`, `contact_details`, `map_embed`

**Coverage:** 100%

---

## Section-to-Schema Quick Reference

| Section Type | Provides Schemas |
|--------------|------------------|
| `hero` | WebPageElement, WebPage.mainEntity |
| `page_header` | WebPage.headline |
| `intro_section` | WebPageElement |
| `feature_grid` | ItemList, ListItem |
| `product_showcase` | Product, Offer |
| `menu_display` | FoodEstablishment.hasMenu, Menu |
| `service_grid` | Service, Service.serviceType, Service.provider |
| `hours_display` | LocalBusiness.openingHoursSpecification, OpeningHoursSpecification |
| `contact_details` | LocalBusiness.address, LocalBusiness.telephone, LocalBusiness.email, ContactPoint |
| `map_embed` | LocalBusiness.geo, GeoCoordinates |
| `testimonial_slider` | Organization.review, LocalBusiness.review, Review |
| `image_gallery` | ImageGallery, ImageObject |
| `team_showcase` | ItemList, Person |
| `timeline` | ItemList, ListItem |
| `pricing_cards` | Product.offers, Service.offers, Offer |
| `faq` | FAQPage, Question, Answer |
| `call_to_action_banner` | WebPageElement |

---

## Usage Example

**Scenario:** User requests "Create a bakery website" with strictness 3

**Step 1:** Identify business type = `bakery`

**Step 2:** Look up Bakery → Strictness 3 requirements

**Step 3:** Required schemas:
```
- LocalBusiness.address
- LocalBusiness.telephone
- LocalBusiness.email
- OpeningHoursSpecification
- GeoCoordinates
- Product
- Review
- ImageGallery
- WebPage.headline
- WebPageElement
```

**Step 4:** Required sections for home page:
```
- hero (provides: WebPageElement, WebPage.mainEntity)
- product_showcase (provides: Product, Offer)
- hours_display (provides: OpeningHoursSpecification)
- testimonial_slider (provides: Review)
- contact_details (provides: LocalBusiness.address, telephone, email)
- map_embed (provides: GeoCoordinates)
- image_gallery (provides: ImageGallery, ImageObject)
```

**Result:** All 9 required schemas satisfied ✅

---

## Validation

Use the MCP tool to validate:

```javascript
validate_structured_data_completeness(
  business_type: "bakery",
  strictness: 3,
  pages: [
    {
      id: "home",
      sections: ["hero", "product_showcase", "hours_display", ...]
    }
  ]
)
```

Returns:
```json
{
  "valid": true,
  "coverage_percentage": 100.0,
  "missing_required_schemas": []
}
```

---

## Related Documentation

- [PRE-FLIGHT-CHECKLIST.md](./PRE-FLIGHT-CHECKLIST.md) - Validation checklist
- [STRICTNESS-LEVELS.md](./STRICTNESS-LEVELS.md) - Strictness level definitions
- [COMPONENT-CATALOG.md](./COMPONENT-CATALOG.md) - All section types
- [SCHEMA-REFERENCE.md](./SCHEMA-REFERENCE.md) - Schema.org reference

---

**Maintained by:** ASTROFORGE Core Team
**Version:** 1.0.0
