# Extended Schema Types Reference

> New JSON-LD schema types for specialized content domains. Updated January 2026.

---

## Overview

ASTROFORGE now includes comprehensive schema type support for specialized industries and content types. These extended schemas enable richer semantic markup for your site content, improving discoverability, search engine understanding, and enabling more Google Rich Results features.

This guide documents the 12 new schema domains with practical YAML configuration examples for each.

---

## Navigation & Site Structure

### SiteNavigationElement

For encoding site navigation menus and breadcrumb hierarchies in machine-readable format.

**Use when:** You want to help search engines understand your site structure or enable enhanced breadcrumb features.

**Key properties:**
- `name` - Navigation item display name
- `url` - Target URL
- `position` - Position in menu (1-indexed)
- `hasPart` - Child navigation items (for dropdown menus)

**Configuration:**

```yaml
# site_config.yaml - optional global navigation schema
navigation:
  - name: "Home"
    url: "/"
    position: 1
  - name: "Products"
    url: "/products/"
    position: 2
    children:
      - name: "Electronics"
        url: "/products/electronics/"
      - name: "Books"
        url: "/products/books/"
  - name: "About"
    url: "/about/"
    position: 3

# Alternative: In page config
structured_data_extra:
  navigation_schema:
    nav_items:
      - name: "Home"
        url: "/"
      - name: "Services"
        url: "/services/"
```

**Examples:**
- Main site navigation menu with dropdowns
- Breadcrumb navigation
- Footer links
- Sitemap structure

---

## Product Identification

### Barcode & QRCode

For encoding product barcodes and QR codes in structured format.

**Use when:** You're documenting products with barcode/QR codes, running an inventory site, or product catalog.

**Key properties:**
- Barcode: `codeValue`, `codingSystem` (EAN, UPC, Code128, etc.)
- QRCode: `codeValue`, `errorCorrectionLevel` (L, M, Q, H)

**Configuration:**

```yaml
# config/<project>/collections/products/product-item.yaml
slug: product-001

en:
  name: "Widget Pro"
  description: "Premium widget product"

barcode_type: "EAN"
barcode_value: "5901234123457"
barcode_image: "/barcodes/widget-pro.png"

# For QR codes
qr_value: "https://shop.example.com/product/widget-pro"
qr_image: "/qr-codes/widget-pro.png"
error_correction_level: "H"  # High error correction
```

**Structured data:**

```yaml
structured_data_extra:
  barcode:
    type: "Barcode"
    code_type: "EAN"
    code_value: "5901234123457"
```

**Examples:**
- Retail product catalogs
- Inventory tracking systems
- Product packaging
- Mobile app linking

---

## Legal Services

### LegalService, Attorney, Notary, Law Firm

For documenting legal service providers, attorneys, notaries, and law firms.

**Use when:** Your site provides legal services or lists legal professionals.

**Components:**
- `LegalService` - General legal service provider
- `Attorney` - Individual attorney with bar number, practice areas
- `Notary` - Notary public services
- `LegalOrganization` - Law firm as organization

**Configuration:**

```yaml
# config/<project>/collections/legal/attorney.yaml
slug: john-doe-esq

en:
  name: "John Doe, Esq."
  job_title: "Senior Partner"
  description: "Specializing in corporate and contract law with 20+ years experience"

email: "john@lawfirm.com"
telephone: "+1-555-0123"

# License/bar number
bar_number: "NY123456"
years_experience: 25

# Practice areas
practice_areas:
  - "Corporate Law"
  - "Contract Law"
  - "Mergers & Acquisitions"

# Education
education:
  - institution: "Harvard Law School"
    degree: "Juris Doctor"

# Office location
address:
  street: "100 Main Street"
  city: "New York"
  postal_code: "10001"
  country: "US"

# Geo coordinates for maps
geo:
  latitude: 40.7128
  longitude: -74.0060

# Hours of operation
opening_hours:
  - "Mo-Fr 09:00-17:00"

# Ratings
rating:
  value: 4.8
  count: 150
```

**Law firm example:**

```yaml
slug: doe-smith-law

en:
  name: "Doe & Smith Law"
  description: "Full-service law firm serving businesses and individuals"

specializations:
  - "Corporate Law"
  - "Litigation"
  - "Intellectual Property"

# Partners/employees
attorneys:
  - name: "John Doe"
    jobTitle: "Senior Partner"
  - name: "Jane Smith"
    jobTitle: "Partner"

founding_date: "1995-01-15"
number_of_employees: 45
```

**Examples:**
- Law firm websites
- Attorney directories
- Legal professional profiles
- Bar association listings

---

## Financial Services

### InsuranceAgency, FinancialService, FinancialProduct, LoanOrCredit

For banks, insurance companies, credit unions, and financial product offerings.

**Use when:** Offering insurance, banking services, or financial products.

**Components:**
- `InsuranceAgency` - Insurance provider
- `FinancialService` - Banks, credit unions, accounting
- `FinancialProduct` - Specific products (accounts, cards)
- `LoanOrCredit` - Mortgages, loans, lines of credit

**Configuration:**

```yaml
# Insurance agency example
# config/<project>/collections/insurance/state-farm.yaml
slug: insurance-provider-1

en:
  name: "State Farm Insurance"
  description: "Full service insurance agency"

telephone: "+1-555-0200"
email: "info@statefarm.local"

insurance_types:
  - "Auto"
  - "Home"
  - "Life"
  - "Business"

address:
  street: "123 Insurance Way"
  city: "Anytown"
  postal_code: "12345"
  country: "US"

area_served:
  - "New York"
  - "New Jersey"
  - "Pennsylvania"

opening_hours:
  - "Mo-Fr 08:00-18:00"
  - "Sa 09:00-14:00"

rating:
  value: 4.6
  count: 2800
```

**Financial product example:**

```yaml
slug: checking-premier

en:
  name: "Premier Checking Account"
  description: "High-yield checking account with premium features"

provider: "First National Bank"

# Interest rate
interest_rate: 2.5  # APY
interest_rate_type: "APY"

minimum_balance: 1000
annual_fee: 0

benefits:
  - "No monthly fees"
  - "Free unlimited transactions"
  - "Debit card included"
  - "Mobile banking"

requirements:
  - "Minimum $1,000 opening deposit"
  - "U.S. resident"
```

**Loan/credit example:**

```yaml
slug: mortgage-30-fixed

en:
  name: "30-Year Fixed Rate Mortgage"
  description: "Traditional mortgage with fixed rate for 30 years"

provider: "First National Mortgage"

loan_type: "Mortgage"
interest_rate: 6.5  # Current rate
interest_rate_type: "APR"
loan_term: "30 years"
repayment_frequency: "Monthly"

requirements:
  - "Credit score 620+"
  - "Debt-to-income ratio under 50%"
  - "Minimum 3% down payment"

grace_period: "6 months"
```

**Examples:**
- Insurance agency websites
- Bank account comparisons
- Credit card offerings
- Mortgage/loan product pages
- Financial product reviews

---

## Civic & Government

### GovernmentOrganization, NGO, Nonprofit, GovernmentBuilding

For government agencies, nonprofits, NGOs, and civic institutions.

**Use when:** Documenting government services, nonprofits, or civic organizations.

**Components:**
- `GovernmentOrganization` - Federal, state, local agencies
- `NGO` - International non-governmental organizations
- `Nonprofit` - Tax-exempt organizations (501c3, etc.)
- `GovernmentBuilding` - City halls, courthouses, etc.

**Configuration:**

```yaml
# Government organization
# config/<project>/collections/civic/city-government.yaml
slug: city-hall

en:
  name: "City of Springfield"
  description: "Municipal government serving Springfield"

url: "https://cityofspringfield.gov"
jurisdiction: "Springfield, Illinois"
mission: "To provide excellent services to Springfield residents"

address:
  street: "1 Main Street"
  city: "Springfield"
  postal_code: "62701"
  country: "US"

contact_point:
  telephone: "+1-217-555-0100"
  email: "info@cityofspringfield.gov"
  contactType: "Government Service"
```

**Nonprofit example:**

```yaml
slug: local-food-bank

en:
  name: "Springfield Community Food Bank"
  description: "Fighting hunger in our community"

mission: "To provide nutritious food to individuals and families in need"
tax_status: "501(c)(3)"
donation_url: "https://example.com/donate"

founding_date: "2010-03-15"

address:
  street: "456 Charity Lane"
  city: "Springfield"
  postal_code: "62701"
  country: "US"
```

**Government building:**

```yaml
slug: courthouse

en:
  name: "Sangamon County Courthouse"
  description: "County courthouse and administrative center"

building_type: "Courthouse"

departments:
  - "Circuit Courts"
  - "County Assessor"
  - "County Clerk"

address:
  street: "200 South 9th Street"
  city: "Springfield"
  postal_code: "62701"
  country: "US"

geo:
  latitude: 39.7817
  longitude: -89.6501

opening_hours:
  - "Mo-Fr 08:00-17:00"
```

**Examples:**
- City/town government sites
- Nonprofit organization directories
- NGO profiles
- Government service pages

---

## Digital Assets

### 3DModel, ArchiveOrganization, DataCatalog

For 3D models, digital archives, and research datasets.

**Use when:** Hosting 3D assets, digital archives, or datasets.

**Components:**
- `3DModel` - 3D model files
- `ArchiveOrganization` - Digital archives, libraries
- `DataCatalog` - Collections of datasets
- `Dataset` - Individual research data

**Configuration:**

```yaml
# 3D Model
# config/<project>/collections/models/product-3d.yaml
slug: widget-3d-model

en:
  name: "Widget Pro - 3D Model"
  description: "Interactive 3D model of our Widget Pro product"

content_url: "/models/widget-pro.gltf"
encoding_format: "model/gltf+json"
file_size: "2.4MB"

thumbnail_url: "/models/widget-pro-thumb.jpg"
is_resizable: true

author: "3D Design Team"
date_created: "2025-10-15"
license_url: "https://creativecommons.org/licenses/by/4.0/"
```

**Archive organization:**

```yaml
slug: digital-archive

en:
  name: "Springfield Digital Archives"
  description: "Historical documents and collections from Springfield"

archive_type: "Digital Archive"
holdings_description: "Over 50,000 historical documents spanning 1850-2000"

founding_date: "2012-06-01"

address:
  street: "555 Archive Drive"
  city: "Springfield"
  postal_code: "62701"
  country: "US"
```

**Data catalog:**

```yaml
slug: climate-datasets

en:
  name: "Climate Research Data Catalog"
  description: "Comprehensive collection of climate and weather datasets"

dataset_list:
  - "@type": "Dataset"
    name: "Temperature Data 2024"
    description: "Global temperature measurements"
  - "@type": "Dataset"
    name: "Precipitation Data 2024"
    description: "Rainfall measurements"

date_published: "2025-01-01"
license_url: "https://creativecommons.org/licenses/by/4.0/"
```

**Examples:**
- 3D model marketplaces
- Museum digital collections
- Research data repositories
- Open data portals

---

## Broadcasting

### BroadcastService, RadioStation, TelevisionStation, Consortium

For radio/TV stations, broadcast networks, and broadcasting consortiums.

**Use when:** Operating broadcast media or documenting broadcast services.

**Components:**
- `BroadcastService` - Network or broadcast service
- `RadioStation` - Radio station (FM/AM)
- `TelevisionStation` - TV station
- `Consortium` - Group of broadcast organizations

**Configuration:**

```yaml
# Radio station
# config/<project>/collections/broadcast/radio-station.yaml
slug: kiis-fm

en:
  name: "KIIS FM"
  description: "Top 40 radio station serving Southern California"

broadcast_frequency: "102.7 FM"
call_sign: "KIIS"
broadcast_format: "Top 40"

broadcast_area: "Los Angeles, California"
broadcast_timezone: "America/Los_Angeles"
in_language: "en-US"

affiliate_of: "iHeartRadio"

url: "https://kiisfm.com"
```

**Television station:**

```yaml
slug: channel-7

en:
  name: "WBBM Channel 7"
  description: "CBS-affiliated television station in Chicago"

channel_number: "7"
call_sign: "WBBM"

broadcast_area: "Chicago, Illinois"
broadcast_timezone: "America/Chicago"
video_format: "HD"

affiliate_of: "CBS"
in_language: "en-US"
```

**Broadcast network:**

```yaml
slug: broadcast-network

en:
  name: "Regional Broadcast Consortium"
  description: "Multi-state public broadcasting cooperative"

member_organizations:
  - "WBBM Chicago"
  - "WLS Chicago"
  - "WFLD Chicago"

founding_date: "2000-01-01"
location: "Chicago, Illinois"
```

**Examples:**
- Radio station websites
- TV station listings
- Broadcast network directories
- Streaming service listings

---

## Religious Places

### PlaceOfWorship, Mosque, Church, Synagogue, BuddhistTemple, HinduTemple, Cemetery

For documenting religious institutions and buildings.

**Use when:** Documenting places of worship or religious institutions.

**Components:**
- `PlaceOfWorship` - Generic place of worship
- `Mosque` - Islamic places of worship
- `Church` - Christian churches
- `Synagogue` - Jewish synagogues
- `BuddhistTemple` - Buddhist temples
- `HinduTemple` - Hindu temples
- `Cemetery` - Cemeteries and burial grounds

**Configuration:**

```yaml
# Church
# config/<project>/collections/places/first-church.yaml
slug: first-church

en:
  name: "First Methodist Church"
  description: "Historic Methodist congregation"

denomination: "Methodist"
pastor: "Reverend John Smith"

address:
  street: "100 Church Lane"
  city: "Springfield"
  postal_code: "62701"
  country: "US"

geo:
  latitude: 39.7817
  longitude: -89.6501

telephone: "+1-217-555-0300"

service_times:
  - "Sunday 8:00 AM - Sunrise Service"
  - "Sunday 10:30 AM - Main Service"
  - "Wednesday 7:00 PM - Bible Study"

opening_hours:
  - "Mo-Fr 09:00-17:00"
  - "Sa 09:00-14:00"
  - "Su 08:00-12:00"
```

**Mosque:**

```yaml
slug: central-mosque

en:
  name: "Central Islamic Center"
  description: "Community mosque and Islamic learning center"

imam: "Imam Abdullah Khan"

prayer_times:
  Fajr: "05:45"
  Dhuhr: "12:30"
  Asr: "15:45"
  Maghrib: "18:15"
  Isha: "19:45"
```

**Cemetery:**

```yaml
slug: evergreen-cemetery

en:
  name: "Evergreen Memorial Cemetery"
  description: "Historic burial ground"

address:
  street: "200 Cemetery Road"
  city: "Springfield"
  postal_code: "62701"
  country: "US"

opening_hours:
  - "Mo-Su 08:00-17:00"

notable_interments:
  - "Abraham Lincoln"
  - "Mary Todd Lincoln"

operator: "Springfield Municipal Parks"
```

**Examples:**
- Church/temple directories
- Place of worship finders
- Cemetery records
- Religious organization sites

---

## Commerce Policy

### MerchantReturnPolicy, ShippingDeliveryTime, OfferShippingDetails

For e-commerce return policies, shipping options, and delivery specifications.

**Use when:** Running e-commerce or marketplace operations.

**Components:**
- `MerchantReturnPolicy` - Return policy rules
- `ShippingDeliveryTime` - Shipping timelines
- `OfferShippingDetails` - Per-offer shipping info

**Configuration:**

```yaml
# In product/offer structured data
structured_data_extra:
  shipping_and_returns:
    # Return policy
    return_policy:
      name: "30-Day Money Back Guarantee"
      category: "MerchantReturnFiniteReturnWindow"
      days: 30
      method: "ReturnByMail"
      fees: "FreeReturn"
      refund_type: "FullRefund"
      country: "US"

    # Shipping details
    shipping_details:
      rate: "5.99"
      destination: "US"
      delivery_time:
        handling_days:
          min: 1
          max: 2
        transit_days:
          min: 5
          max: 7
```

**Return policy guide:**

**Return policy categories:**
- `MerchantReturnFiniteReturnWindow` - Returns within specified days
- `MerchantReturnUnlimitedWindow` - No time limit on returns
- `MerchantReturnNotPermitted` - No returns accepted
- `MerchantReturnUnspecified` - Policy unclear

**Return methods:**
- `ReturnByMail` - Customers mail items back
- `ReturnInStore` - Returns at physical location

**Return fees:**
- `FreeReturn` - No cost to return
- `ReturnShippingFees` - Customer pays shipping
- `RestockingFees` - Restocking charge applied
- `ReturnFeesCustomerResponsibility` - Customer pays all costs

**Refund types:**
- `FullRefund` - 100% of purchase price
- `StoreCreditRefund` - Store credit instead of refund
- `ExchangeRefund` - Replacement item offered

**Examples:**
- Product pages with returns
- Shipping cost calculators
- Checkout policies
- Marketplace listings

---

## Visual Art

### VisualArtwork, Sculpture, Painting, Photograph

For galleries, museums, art collections, and portfolio sites.

**Use when:** Showcasing visual art, photography, or sculptures.

**Components:**
- `VisualArtwork` - Generic artwork
- `Sculpture` - Sculpture and 3D art
- `Painting` - Paintings and drawings
- `Photograph` - Photography

**Configuration:**

```yaml
# Painting
# config/<project>/collections/artwork/starry-night.yaml
slug: starry-night-analysis

en:
  name: "The Starry Night - Analysis"
  description: "Detailed study of Van Gogh's masterpiece"

artist: "Vincent van Gogh"
date_created: "1889-06-29"
medium: "Oil on canvas"
dimensions: "73.7 cm × 92.1 cm"
art_form: "Painting"

location: "Museum of Modern Art, New York"

keywords:
  - "Post-Impressionism"
  - "Oil Painting"
  - "Landscape"
```

**Sculpture:**

```yaml
slug: david-statue

en:
  name: "David"
  description: "Renaissance marble sculpture"

artist: "Michelangelo"
date_created: "1504"
material: "Carrara Marble"
height: "5.17 meters"
location: "Galleria dell'Accademia, Florence"
```

**Photograph:**

```yaml
slug: moonrise-hernandez

en:
  name: "Moonrise, Hernandez, New Mexico"
  description: "Iconic landscape photograph"

photographer: "Ansel Adams"
date_created: "1941-09-01"
camera: "Hasselblad"
settings: "f/8, ISO 100"
location: "Hernandez, New Mexico"

art_form: "Photograph"
```

**Examples:**
- Museum collection pages
- Photography portfolios
- Art gallery websites
- Artist profiles
- Art marketplace listings

---

## Live Content

### LiveBlogPosting, ClaimReview

For live event coverage, fact-checking, and real-time updates.

**Use when:** Covering live events or fact-checking claims.

**Components:**
- `LiveBlogPosting` - Real-time event coverage
- `ClaimReview` - Fact-checking and claim reviews
- `Claim` - Individual claims being reviewed

**Configuration:**

```yaml
# Live blog
# config/<project>/collections/live/election-night-2026.yaml
slug: election-coverage-2026

en:
  headline: "Election Night 2026 - Live Coverage"
  description: "Real-time updates as results come in"

date_published: "2026-11-03"
coverage_start_time: "2026-11-03T20:00:00Z"
coverage_end_time: "2026-11-04T06:00:00Z"

author_name: "News Team"
author_url: "/team/news/"

keywords:
  - "Election 2026"
  - "Results"
  - "Politics"

article_section: "News"

live_blog_updates:
  - headline: "Polls close in Eastern states"
    body: "Polls have closed in NY, PA, and other key states..."
    date_published: "2026-11-03T21:00:00Z"
  - headline: "First results coming in"
    body: "Early returns show tight races in several districts..."
    date_published: "2026-11-03T21:15:00Z"
```

**Fact-check claim:**

```yaml
# config/<project>/collections/claims/covid-vaccine.yaml
slug: claim-covid-vaccine

en:
  claim_reviewed: "COVID-19 vaccines cause autism"

date_published: "2026-01-15"

author_name: "Fact Check Daily"

review_rating:
  rating: 1  # False
  best: 5
  worst: 1
  label: "False"
```

**Examples:**
- Sports event live blogs
- Election night coverage
- Conference/event updates
- Fact-checking websites
- News alert coverage

---

## Property Values

### PropertyValue, QuantitativeValue, DefinedTerm

For adding custom metadata, specifications, and structured properties.

**Use when:** Adding product specs, measurements, or custom attributes.

**Components:**
- `PropertyValue` - Key-value metadata pairs
- `QuantitativeValue` - Numeric measurements with units
- `DefinedTerm` - Standardized classifications
- `DefinedTermSet` - Collections of terms

**Configuration:**

```yaml
# Product with specifications (PropertyValue)
structured_data_extra:
  specifications:
    - name: "Color"
      value: "Midnight Blue"
    - name: "Material"
      value: "Premium Cotton"
    - name: "Weight"
      value: 500
      unit_code: "GRM"
      unit_text: "grams"

# Using DefinedTerm for certifications
certifications:
  - name: "Organic"
    term_code: "USDA-ORG"
    url: "https://usda.gov/organic"
  - name: "Fair Trade"
    term_code: "FT-CERT"
    url: "https://fairtrade.net"

# Measurements with ranges
dimensions:
  - name: "Height"
    value: 180
    min_value: 175
    max_value: 185
    unit_code: "CMT"
    unit_text: "centimeters"
```

**Unit codes reference:**

Common UN/CEFACT codes:
- Weight: `GRM` (gram), `KGM` (kilogram), `LBR` (pound)
- Length: `MTR` (meter), `CMT` (centimeter), `INH` (inch)
- Volume: `LTR` (liter), `MLT` (milliliter), `GLL` (gallon)
- Time: `DAY` (day), `HUR` (hour), `MIN` (minute)
- Temperature: `CEL` (celsius), `FAH` (fahrenheit)

**Examples:**
- Product specifications
- Food/nutrition labels
- Technical specifications
- Measurement/rating systems
- Certification badges

---

## Implementation Notes

### Adding to structured_data_extra

Most extended schemas are added via the `structured_data_extra` field in collection items:

```yaml
# Item YAML
slug: item-name

en:
  title: "Item Title"
  # ... other content

# Add extended schemas
structured_data_extra:
  schema_type: "SchemaName"
  # ... schema properties
```

### Multilingual Support

Extended schemas inherit the multilingual system from their parent collections:

```yaml
slug: item

en:
  name: "English Name"
  description: "English description"

hr:
  name: "Hrvatsko Ime"
  description: "Hrvatski opis"

structured_data_extra:
  # Shared across all languages
  rating:
    value: 4.5
    count: 100
```

### Validation

All extended schemas are validated through the Pydantic model system. Run validation before deployment:

```bash
just test-pydantic-sync
just validate <project>
```

---

## Common Patterns

### Location-Based Schema

Many schemas support location data for map integration:

```yaml
address:
  street: "123 Main Street"
  city: "Springfield"
  postal_code: "62701"
  country: "US"

geo:
  latitude: 39.7817
  longitude: -89.6501

opening_hours:
  - "Mo-Fr 09:00-17:00"
  - "Sa 10:00-14:00"
```

### Ratings and Reviews

Most business/service schemas support ratings:

```yaml
rating:
  value: 4.5      # 1-5 scale
  count: 240      # Number of reviews
  best: 5         # Optional: best possible
  worst: 1        # Optional: worst possible
```

### Contact Information

Standard across many organization schemas:

```yaml
telephone: "+1-555-0123"
email: "contact@example.com"

contact_point:
  telephone: "+1-555-0123"
  email: "info@example.com"
  contactType: "Customer Service"
```

### Social Media / External Links

Use for professional profiles and social presence:

```yaml
same_as:
  - "https://facebook.com/company"
  - "https://twitter.com/company"
  - "https://linkedin.com/company"
  - "https://instagram.com/company"
```

---

## SEO Benefits

Using extended schemas provides:

1. **Enhanced Search Results** - Rich snippets with ratings, prices, availability
2. **Google Rich Results** - Eligibility for featured snippets, carousels
3. **Knowledge Graph** - Better entity recognition in search
4. **Voice Search** - Improved structured data for assistant compatibility
5. **Improved CTR** - More detailed results lead to higher click-through rates

---

## Testing Extended Schemas

Validate your schemas using:

1. **Google Rich Results Test**: https://search.google.com/test/rich-results
2. **Schema.org Validator**: https://schema.org/
3. **Structured Data Testing Tool**: Available in Google Search Console

Example validation command:

```bash
just ai-check <project>
```

---

## More Information

- Full Python API: `/Users/kovachevich/DEV-25/ASTROFORGE-V2/src_py/jsonld/types/`
- Schema.org documentation: https://schema.org
- Original schema reference: [SCHEMA-REFERENCE.md](./SCHEMA-REFERENCE.md)

---

*Last updated: 2026-01-19*
