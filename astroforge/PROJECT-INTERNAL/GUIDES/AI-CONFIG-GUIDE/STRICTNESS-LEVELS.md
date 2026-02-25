# Schema.org Strictness Levels

**Purpose:** Control the completeness of Schema.org structured data generation

**Field:** `strictness` parameter (integer 1-3)

---

## Overview

The `strictness` level determines how much Schema.org structured data to generate in `site_identity`. Higher strictness = more complete structured data = better SEO.

**Key principle:** More structured data = better search engine visibility

---

## Level 1: Basic (Minimum Viable)

**When to use:** Quick prototypes, minimal SEO requirements

**Required fields:**
```yaml
site_identity:
  type: <Schema.org type>
  name: <Business name>
  description: <1-2 sentence description>
```

**Example:**
```yaml
site_identity:
  type: Restaurant
  name: Bella Italia
  description: Italian restaurant serving authentic cuisine
```

**SEO impact:** Minimal - just establishes what the business is

---

## Level 2: Standard (Recommended)

**When to use:** Most production websites (DEFAULT)

**Required fields:**
```yaml
site_identity:
  type: <Schema.org type>
  name: <Business name>
  description: <Detailed 2-3 sentence description>
  address:
    streetAddress: <Street address>
    addressLocality: <City>
    postalCode: <Postal code>
    addressCountry: <2-letter country code>
  contact_point:
    telephone: <Phone with country code>
    email: <Email address>
    contactType: customer service
  price_range: <$, $$, $$$, or $$$$>
  same_as:
    - <Social media URL 1>
    - <Social media URL 2>
```

**Example:**
```yaml
site_identity:
  type: Restaurant
  name: Bella Italia
  description: Family-owned Italian restaurant in downtown Zagreb serving authentic pasta, pizza, and regional wines since 1995.
  address:
    streetAddress: Ilica 42
    addressLocality: Zagreb
    postalCode: '10000'
    addressCountry: HR
  contact_point:
    telephone: +385-1-234-5678
    email: info@bella-italia.hr
    contactType: customer service
  price_range: $$
  same_as:
    - https://facebook.com/bellaitaliazagreb
    - https://instagram.com/bellaitaliazg
```

**SEO impact:** Good - provides rich context for search engines

---

## Level 3: Strict/Complete (Maximum SEO)

**When to use:** High-visibility websites, businesses prioritizing local SEO

**Required:** All Level 2 fields PLUS type-specific enrichment

**Additional required fields:**
```yaml
site_identity:
  # ... all Level 2 fields ...
  founding_date: <ISO date>
  logo_url: <URL to logo>

  # Geographic data
  geo:
    latitude: <decimal degrees>
    longitude: <decimal degrees>
  areaServed: <Country or region names>

  # Type-specific fields (examples):
  servesCuisine: <Cuisine types>  # For Restaurant
  openingHours:  # For LocalBusiness
    - Mo-Fr 09:00-22:00
    - Sa 10:00-23:00
  hasOfferCatalog:  # For Store/Service
    - Product/Service 1
    - Product/Service 2
  knowsAbout:  # For ProfessionalService
    - Expertise area 1
    - Expertise area 2
  aggregateRating:  # If applicable
    ratingValue: 4.5
    reviewCount: 127
  priceRange: $$
```

**Example:**
```yaml
site_identity:
  type: Restaurant
  name: Bella Italia
  logo_url: https://bella-italia.hr/images/logo.png
  description: Family-owned Italian restaurant in downtown Zagreb serving authentic pasta, pizza, and regional wines. Established in 1995, we import ingredients directly from Italy and offer traditional recipes passed down through generations.
  founding_date: '1995-06-15'
  address:
    streetAddress: Ilica 42
    addressLocality: Zagreb
    addressRegion: Zagreb County
    postalCode: '10000'
    addressCountry: HR
  contact_point:
    telephone: +385-1-234-5678
    email: info@bella-italia.hr
    contactType: customer service
    availableLanguage: Croatian, English, Italian
    areaServed: Croatia
  geo:
    latitude: 45.8150
    longitude: 15.9819
  price_range: $$
  priceRange: $$
  areaServed: Croatia
  servesCuisine:
    - Italian
    - Mediterranean
  openingHours:
    - Mo-Fr 11:00-23:00
    - Sa-Su 12:00-00:00
  hasOfferCatalog:
    - Fresh Pasta
    - Wood-fired Pizza
    - Italian Wines
    - Desserts
  aggregateRating:
    ratingValue: 4.7
    reviewCount: 342
  acceptsReservations: true
  same_as:
    - https://facebook.com/bellaitaliazagreb
    - https://instagram.com/bellaitaliazg
    - https://www.tripadvisor.com/Restaurant_Review-bella-italia
```

**SEO impact:** Maximum - comprehensive data for rich search results, local SEO, review stars, business hours in search

---

## Type-Specific Fields by Business Type

### Restaurant / FoodEstablishment
```yaml
servesCuisine: <cuisine types>
openingHours: <hours array>
acceptsReservations: <true/false>
hasMenu: <menu URL>
starRating: <rating if applicable>
```

### ProfessionalService / Organization
```yaml
knowsAbout: <expertise areas>
hasOfferCatalog: <services offered>
areaServed: <service regions>
award: <awards received>
numberOfEmployees: <employee count>
```

### LocalBusiness / Store
```yaml
openingHours: <hours array>
hasOfferCatalog: <product categories>
paymentAccepted: <payment methods>
currenciesAccepted: <currencies>
```

### Medical / HealthOrganization
```yaml
medicalSpecialty: <specialties>
availableService: <services>
openingHours: <hours array>
```

### Legal / Attorney
```yaml
areaServed: <practice areas>
knowsAbout: <legal specialties>
priceRange: <fee range>
```

---

## Implementation Rules

### For AI Config Generation

When generating configs:

**Level 1:** Include only `type`, `name`, `description`

**Level 2:** Include all fields from Level 1 + `address`, `contact_point`, `price_range`, `same_as`

**Level 3:** Include all fields from Level 2 + `founding_date`, `logo_url`, `geo`, type-specific fields, and any other relevant Schema.org properties

### Type-Specific Field Selection

**For Level 3, MUST include type-specific fields:**

| Business Type | Required Additional Fields |
|---------------|---------------------------|
| Restaurant | `servesCuisine`, `openingHours`, `acceptsReservations` |
| Store/Shop | `openingHours`, `hasOfferCatalog`, `paymentAccepted` |
| ProfessionalService | `knowsAbout`, `hasOfferCatalog`, `areaServed` |
| LocalBusiness | `openingHours`, `geo`, `areaServed` |
| MedicalOrganization | `medicalSpecialty`, `availableService`, `openingHours` |

### Validation Requirements

- **Level 1:** Only `type`, `name`, `description` validated
- **Level 2:** Address must have at least `streetAddress`, `addressLocality`, `addressCountry`
- **Level 3:** All fields must be complete, realistic, and business-appropriate

---

## Examples by Business Type & Level

### Bakery

**Level 1:**
```yaml
type: Bakery
name: Sweet Dreams
description: Traditional bakery offering fresh bread and pastries
```

**Level 2:**
```yaml
type: Bakery
name: Sweet Dreams
description: Traditional Croatian bakery in Zagreb offering fresh bread, pastries, and cakes
address:
  streetAddress: Ilica 127
  addressLocality: Zagreb
  postalCode: '10000'
  addressCountry: HR
contact_point:
  telephone: +385-1-234-5678
  email: info@sweetdreams.hr
  contactType: customer service
price_range: $
same_as:
  - https://facebook.com/sweetdreamszg
  - https://instagram.com/sweetdreamszg
```

**Level 3:**
```yaml
type: Bakery
name: Sweet Dreams
logo_url: /images/logo.png
description: Traditional Croatian bakery established in 1994, offering freshly baked bread, artisan pastries, and celebration cakes. Using local ingredients and traditional recipes.
founding_date: '1994-03-15'
address:
  streetAddress: Ilica 127
  addressLocality: Zagreb
  addressRegion: Zagreb County
  postalCode: '10000'
  addressCountry: HR
contact_point:
  telephone: +385-1-234-5678
  email: info@sweetdreams.hr
  contactType: customer service
  availableLanguage: Croatian, English
  areaServed: Croatia
geo:
  latitude: 45.8150
  longitude: 15.9819
price_range: $
priceRange: $
areaServed: Zagreb, Croatia
servesCuisine: Croatian
openingHours:
  - Mo-Fr 06:00-20:00
  - Sa 06:00-18:00
  - Su 07:00-15:00
hasOfferCatalog:
  - Fresh Bread
  - Pastries
  - Celebration Cakes
  - Cookies
acceptsReservations: false
paymentAccepted: Cash, Credit Card, Debit Card
same_as:
  - https://facebook.com/sweetdreamszg
  - https://instagram.com/sweetdreamszg
```

### Software Agency

**Level 3:**
```yaml
type: ProfessionalService
name: DevAgency
logo_url: /images/logo.png
description: Full-stack software development agency specializing in web applications, mobile apps, and cloud solutions. Serving clients across Europe since 2015.
founding_date: '2015-04-01'
address:
  streetAddress: Riva 1
  addressLocality: Rijeka
  postalCode: '51000'
  addressCountry: HR
contact_point:
  telephone: +385-51-123-456
  email: hello@devagency.hr
  contactType: customer service
  availableLanguage: Croatian, English, German
geo:
  latitude: 45.3271
  longitude: 14.4422
areaServed: Europe
knowsAbout:
  - Web Development
  - Mobile App Development
  - Cloud Architecture
  - DevOps
  - UI/UX Design
hasOfferCatalog:
  - Custom Web Applications
  - Mobile Apps (iOS/Android)
  - Cloud Migration
  - Technical Consulting
  - Maintenance & Support
numberOfEmployees: 15
award:
  - Best Tech Startup 2018
  - Innovation Award 2020
same_as:
  - https://github.com/devagency
  - https://linkedin.com/company/devagency
  - https://twitter.com/devagency
```

---

## Quick Reference

| Level | Name | Fields | SEO Impact | Use Case |
|-------|------|--------|------------|----------|
| 1 | Basic | type, name, description | Minimal | Prototypes |
| 2 | Standard | + address, contact, social | Good | Most sites |
| 3 | Strict | + geo, hours, offerings, ratings | Maximum | High-visibility |

**Default: Level 2**

**Recommendation:** Use Level 3 for any business prioritizing local SEO or search visibility.

---

## Enforcement (NEW - 2026-01-28)

### Automated Validation

The ASTROFORGE system now **automatically enforces** structured data requirements based on strictness level and business type.

### How It Works

1. **Pre-Generation Requirements Loading**
   - System queries `config://validation/requirements/{business_type}/{strictness}`
   - Receives list of required Schema.org types and sections
   - AI uses this to guide generation

2. **During Generation**
   - AI selects sections that provide required schemas
   - Section-to-schema mappings are available via MCP
   - AI can validate completeness before outputting

3. **Post-Generation Validation**
   - Server automatically runs `validate_structured_data_coverage()`
   - Checks if generated config satisfies requirements
   - **Strictness 3:** Rejects output if coverage < 100% (HTTP 400)
   - **Strictness 2:** Warns if coverage < 70%
   - **Strictness 1:** Warns if coverage < 50%

### Coverage Requirements by Level

| Strictness | Minimum Coverage | Enforcement |
|------------|------------------|-------------|
| 1 (Basic) | 50% of required schemas | Warning only |
| 2 (Standard) | 70% of required schemas | Warning + recommendation |
| 3 (Complete) | **100% of required schemas** | **BLOCKING - rejects output** |

### Example Enforcement (Strictness 3, Bakery)

**Required schemas for bakery at strictness 3:**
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

**If generated config only provides 8/10 schemas:**
```json
{
  "error": "Strictness 3 requires complete structured data coverage",
  "coverage": "80.0%",
  "missing_schemas": ["Review", "ImageGallery"],
  "recommendation": "Add sections that provide missing schemas",
  "sections_needed": {
    "Review": ["testimonial_slider"],
    "ImageGallery": ["image_gallery"]
  }
}
```

**Response:** HTTP 400 - Config rejected

### MCP Resources for Validation

The AI can query these resources to understand requirements:

1. **`config://validation/requirements/{business_type}/{strictness}`**
   - Returns required schemas and sections for this combination
   - AI should query this BEFORE generating config

2. **`config://structured-data/section-schema-map`**
   - Shows which sections provide which schemas
   - Helps AI choose right sections to satisfy requirements

3. **`config://structured-data/business-type-schemas`**
   - Complete business type requirements reference
   - All levels and all business types

### Pre-Flight Checklist

Before outputting YAML, AI should verify:

- [ ] Queried validation requirements for this business type + strictness
- [ ] Generated `site_identity` with ALL required fields
- [ ] Included sections that provide ALL required schemas
- [ ] Validated with `validate_yaml_config` tool
- [ ] Coverage meets minimum for this strictness level

**See:** [PRE-FLIGHT-CHECKLIST.md](./PRE-FLIGHT-CHECKLIST.md) for complete checklist

### Benefits

1. **Guaranteed Schema Completeness** - Strictness 3 configs have 100% coverage
2. **No Missing Opportunities** - System catches forgotten schemas
3. **Business-Type Aware** - Requirements adapt to business type
4. **Self-Documenting** - AI can query what's needed at any time
5. **Fail-Fast** - Invalid configs rejected before user sees them

### Related Documentation

- [PRE-FLIGHT-CHECKLIST.md](./PRE-FLIGHT-CHECKLIST.md) - Complete validation checklist
- [BUSINESS-TYPE-RULES.md](./BUSINESS-TYPE-RULES.md) - Per-business-type requirements
- [COMPONENT-CATALOG.md](./COMPONENT-CATALOG.md) - Section types and schemas
