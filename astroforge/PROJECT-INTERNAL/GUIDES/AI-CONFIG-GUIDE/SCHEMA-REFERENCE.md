# Schema.org Type Reference

> Complete reference for Schema.org types supported by ASTROFORGE collections.

**NOTE (2026-01-29):** This document uses `# _collection.yaml` as file comment headers in examples. As of the unified config structure, collection configuration is now merged into page files (`pages/<name>.yaml`), not separate `_collection.yaml` files. The YAML content shown is still valid - just place it in the collection page file instead.

---

## @id Entity Linking (Automatic)

ASTROFORGE automatically generates proper @id identifiers for entity linking. **No YAML configuration is needed** - the framework handles this during generation.

### What Gets Generated Automatically

| Schema Type | Generated @id Pattern |
|-------------|----------------------|
| Organization | `{site_domain}/#organization` |
| WebSite | `{site_domain}/#website` |
| WebPage | `{page_url}#webpage` |
| BreadcrumbList | `{page_url}#breadcrumbs` |
| Person (authors) | `{author_page_url}#person` |
| BlogPosting | `{article_url}` |
| CollectionPage | `{collection_url}#collectionpage` |

### Schema Linking (Generated Automatically)

**Homepage** generates 3 linked schemas:
- Organization (site owner)
- WebSite (with SearchAction if configured)
- WebPage (linked to WebSite and Organization)

**Other pages** generate:
- WebPage linked to WebSite and Organization
- BreadcrumbList linked from WebPage

**Blog posts** generate:
- WebPage (with breadcrumb reference)
- BreadcrumbList
- BlogPosting (linked to WebPage as mainEntityOfPage, Organization as publisher)

### Optional: WebSite Search Action

To enable sitelinks searchbox in Google, add to `site_config.yaml`:

```yaml
website_schema:
  search_url_template: "/search?q={search_term_string}"
  alternate_name: "MySite"  # Optional shorter name
```

---

## Supported Schema Types

| Schema Type | Use For | Collection Type Example |
|-------------|---------|------------------------|
| `BlogPosting` | Blog posts, articles | blog |
| `Article` | News articles | news |
| `Person` | Authors, team members | authors, team |
| `CreativeWork` | Portfolio items | portfolio |
| `Product` | E-commerce products | products |
| `Course` | Online courses | courses |
| `Event` | Events, webinars | events |
| `JobPosting` | Job listings | careers |
| `SoftwareApplication` | Software/apps | apps |
| `Book` | Books, e-books | books |
| `Recipe` | Recipes | recipes |
| `Service` | Services offered | services |
| `Organization` | Companies, partners | partners |
| `LocalBusiness` | Local businesses | locations |
| `FAQPage` | FAQ content | faqs |
| `HowTo` | Tutorials, guides | tutorials |
| `Review` | Reviews | reviews |
| `TouristAttraction` | Tourist sites | attractions |
| `Accommodation` | Hotels, rentals | accommodations |
| `Restaurant` | Restaurants | restaurants |
| `Hotel` | Hotels | hotels |
| `Store` | Retail stores | stores |
| `Movie` | Films | movies |
| `MusicRecording` | Songs/tracks | music |
| `VideoGame` | Video games | games |
| `Hospital` | Hospitals | hospitals |
| `CollegeOrUniversity` | Universities | universities |
| `Vehicle` | Vehicles | vehicles |
| `Car` | Automobiles | cars |
| `ProfilePage` | Author/team profiles | profiles |
| `Dataset` | Research data, downloads | datasets |
| `DiscussionForumPosting` | Forum posts, threads | forum |
| `QAPage` | Q&A content | questions |
| `EmployerAggregateRating` | Employer reviews | employers |
| `VacationRental` | Vacation rentals | rentals |

---

## Field Mappings by Schema Type

### BlogPosting / Article

```yaml
# _collection.yaml
collection_type: blog
schema_type: BlogPosting

# Item YAML → Schema.org mapping
en:
  title: "Post Title"           # → headline
  excerpt: "Summary..."         # → description
  content: |                    # → articleBody
    Markdown content...
  featured_image: "/img.jpg"    # → image

# Root level fields
date_published: "2024-01-15"    # → datePublished
date_modified: "2024-01-16"     # → dateModified
author_slug: john-smith         # → author (Person)
category_id: training           # → articleSection
tags:                           # → keywords
  - fitness
  - health
```

### Product

```yaml
# _collection.yaml
collection_type: products
schema_type: Product

# Item YAML → Schema.org mapping
en:
  name: "Product Name"          # → name
  description: "Details..."     # → description
  image: "/product.jpg"         # → image
  sku: "SKU-12345"             # → sku
  brand: "Brand Name"          # → brand.name
  price: 99.99                 # → offers.price
  currency: "EUR"              # → offers.priceCurrency
  availability: "InStock"      # → offers.availability
  rating:                      # → aggregateRating
    value: 4.5
    count: 120
```

### Course

```yaml
# _collection.yaml
collection_type: courses
schema_type: Course

# Item YAML → Schema.org mapping
en:
  name: "Course Title"          # → name
  description: "Learn..."       # → description
  image: "/course.jpg"         # → image
  instructor: "John Doe"       # → instructor.name
  # OR instructor object:
  instructor:
    name: "John Doe"
  price: 199                   # → hasCourseInstance.offers.price
  currency: "EUR"              # → priceCurrency
  mode: "online"               # → courseMode
  duration: "PT10H"            # → timeRequired (ISO 8601)
```

### Event

```yaml
# _collection.yaml
collection_type: events
schema_type: Event

# Item YAML → Schema.org mapping
en:
  name: "Event Title"           # → name
  description: "Details..."     # → description
  image: "/event.jpg"          # → image
  organizer: "Company Name"    # → organizer.name

# Root level (or per-language)
start_date: "2024-06-15T09:00" # → startDate (ISO 8601)
end_date: "2024-06-15T17:00"   # → endDate

# Physical location
venue:
  name: "Conference Center"     # → location.name
  address: "123 Main St"       # → location.address.streetAddress
  city: "Zagreb"               # → location.address.addressLocality
  country: "HR"                # → location.address.addressCountry

# OR virtual location
virtual_location:
  url: "https://zoom.us/..."   # → location.url

# Tickets
tickets:
  - name: "Early Bird"         # → offers.name
    price: 50                  # → offers.price
    currency: "EUR"            # → offers.priceCurrency
    availability: "InStock"    # → offers.availability
```

### JobPosting

```yaml
# _collection.yaml
collection_type: careers
schema_type: JobPosting

# Item YAML → Schema.org mapping
en:
  title: "Job Title"            # → title
  description: "Role..."        # → description
  employment_type: "FULL_TIME" # → employmentType

# Root level
date_posted: "2024-01-15"       # → datePosted
valid_through: "2024-03-15"    # → validThrough

# Location (object or string)
location:
  city: "Zagreb"               # → jobLocation.address.addressLocality
  country: "HR"                # → jobLocation.address.addressCountry

# Salary
salary:
  value: 50000                 # → baseSalary.value.value
  currency: "EUR"              # → baseSalary.currency
  unit: "YEAR"                 # → baseSalary.value.unitText
```

### SoftwareApplication

```yaml
# _collection.yaml
collection_type: apps
schema_type: SoftwareApplication

# Item YAML → Schema.org mapping
en:
  name: "App Name"              # → name
  description: "An app that..." # → description
  image: "/app-icon.png"       # → image
  application_category: "Productivity" # → applicationCategory
  operating_system: "iOS, Android"     # → operatingSystem
  price: 0                     # → offers.price (0 for free)
  currency: "USD"              # → offers.priceCurrency
```

### Book

```yaml
# _collection.yaml
collection_type: books
schema_type: Book

# Item YAML → Schema.org mapping
en:
  name: "Book Title"            # → name
  description: "About..."       # → description
  image: "/book-cover.jpg"     # → image
  author: "Author Name"        # → author.name
  # OR author object:
  author:
    name: "Author Name"
  isbn: "978-3-16-148410-0"   # → isbn
  num_pages: 350              # → numberOfPages
  book_format: "Paperback"    # → bookFormat
  price: 29.99                # → offers.price
  currency: "USD"             # → offers.priceCurrency
```

### Recipe

```yaml
# _collection.yaml
collection_type: recipes
schema_type: Recipe

# Item YAML → Schema.org mapping
en:
  name: "Recipe Name"           # → name
  description: "A delicious..." # → description
  image: "/recipe.jpg"         # → image
  prep_time: "PT30M"           # → prepTime (ISO 8601 duration)
  cook_time: "PT45M"           # → cookTime
  total_time: "PT1H15M"        # → totalTime
  servings: 4                  # → recipeYield
  # OR
  yield: "4 servings"          # → recipeYield

  ingredients:                 # → recipeIngredient (array)
    - "2 cups flour"
    - "1 cup sugar"

  instructions:                # → recipeInstructions (HowToStep array)
    - "Preheat oven to 350°F"
    - "Mix dry ingredients"

  category: "Dessert"          # → recipeCategory
  cuisine: "Italian"           # → recipeCuisine

# Rating (optional)
rating:
  value: 4.8
  count: 52
```

### Service

```yaml
# _collection.yaml
collection_type: services
schema_type: Service

# Item YAML → Schema.org mapping
en:
  name: "Service Name"          # → name
  description: "We provide..."  # → description
  image: "/service.jpg"        # → image
  price: 500                   # → offers.price
  currency: "EUR"              # → offers.priceCurrency
  price_range: "$$"            # → priceRange (if no specific price)
```

### Organization

```yaml
# _collection.yaml
collection_type: partners
schema_type: Organization

# Item YAML → Schema.org mapping
en:
  name: "Partner Company"       # → name
  description: "About..."       # → description
  logo: "/partner-logo.png"    # → logo
  url: "https://partner.com"   # → url
```

### LocalBusiness

```yaml
# _collection.yaml
collection_type: locations
schema_type: LocalBusiness

# Item YAML → Schema.org mapping
en:
  name: "Branch Name"           # → name
  description: "Our branch..."  # → description
  image: "/location.jpg"       # → image
  telephone: "+1-555-0123"     # → telephone
  email: "branch@example.com"  # → email

# Address
address:
  street: "123 Main St"        # → address.streetAddress
  city: "New York"             # → address.addressLocality
  postal_code: "10001"         # → address.postalCode
  country: "US"                # → address.addressCountry

# Geo coordinates
geo:
  latitude: 40.7128
  longitude: -74.0060

# Opening hours
opening_hours:
  - "Mo-Fr 09:00-17:00"        # → openingHours
  - "Sa 10:00-14:00"

price_range: "$$"              # → priceRange
```

### FAQPage

```yaml
# _collection.yaml
collection_type: faqs
schema_type: FAQPage

# Item YAML → Schema.org mapping
en:
  name: "FAQ Category"          # → name
  questions:                    # → mainEntity (Question array)
    - question: "How do I...?"  # → Question.name
      answer: "You can..."      # → Question.acceptedAnswer.text
    - question: "What is...?"
      answer: "It's a..."
```

### HowTo

```yaml
# _collection.yaml
collection_type: tutorials
schema_type: HowTo

# Item YAML → Schema.org mapping
en:
  name: "How to Do Something"   # → name
  description: "Learn how..."   # → description
  image: "/tutorial.jpg"       # → image
  total_time: "PT30M"          # → totalTime (ISO 8601)

  steps:                       # → step (HowToStep array)
    - name: "Step 1"           # → HowToStep.name
      text: "First, you..."    # → HowToStep.text
      image: "/step1.jpg"      # → HowToStep.image
    - name: "Step 2"
      text: "Then, you..."
```

### Review

```yaml
# _collection.yaml
collection_type: reviews
schema_type: Review

# Item YAML → Schema.org mapping
en:
  name: "Review Title"          # → name
  body: "This product is..."    # → reviewBody
  author: "Reviewer Name"       # → author.name
  # OR author object:
  author:
    name: "Reviewer Name"

# Item being reviewed
item_reviewed:
  type: "Product"              # → itemReviewed.@type
  name: "Product Name"         # → itemReviewed.name

# Rating
rating:
  value: 5                     # → reviewRating.ratingValue
  best: 5                      # → reviewRating.bestRating
  worst: 1                     # → reviewRating.worstRating
```

### Person (Authors/Team)

```yaml
# _collection.yaml
collection_type: authors
schema_type: Person

# Item YAML → Schema.org mapping
slug: john-smith               # Used for URLs

en:
  name: "John Smith"            # → name
  bio: "John is a..."          # → description
  job_title: "Senior Writer"   # → jobTitle

image: "/authors/john.jpg"     # → image

social:
  twitter_username: "johnsmith" # → sameAs (Twitter URL)
  instagram: "johnsmith"       # → sameAs (Instagram URL)
  linkedin: "in/johnsmith"     # → sameAs (LinkedIn URL)
```

### CreativeWork (Portfolio)

```yaml
# _collection.yaml
collection_type: portfolio
schema_type: CreativeWork

# Item YAML → Schema.org mapping
en:
  title: "Project Name"         # → name
  short_description: "A..."    # → description
  featured_image: "/project.jpg" # → image
  client: "Client Company"     # → about.name

# Root level
date_completed: "2024-01-15"   # → dateCreated
project_url: "https://..."     # → url
technologies:                  # → keywords
  - "React"
  - "Node.js"
```

---

## ISO 8601 Duration Format

For time-related fields (`prep_time`, `cook_time`, `duration`, `total_time`):

| Duration | ISO 8601 Format |
|----------|-----------------|
| 30 minutes | `PT30M` |
| 1 hour | `PT1H` |
| 1 hour 30 minutes | `PT1H30M` |
| 2 hours | `PT2H` |
| 10 hours | `PT10H` |

---

## Common Patterns

### Price Fields
```yaml
price: 99.99           # Number
currency: "EUR"        # ISO 4217 currency code
```

### Rating Fields
```yaml
rating:
  value: 4.5           # Rating value
  count: 120           # Number of reviews (for aggregate)
  best: 5              # Best possible rating
  worst: 1             # Worst possible rating
```

### Date Fields
```yaml
date_published: "2024-01-15"        # Date only
start_date: "2024-06-15T09:00:00"   # Date + time
```

---

## Extended Schema Types (NEW)

### TouristAttraction

```yaml
# _collection.yaml
collection_type: attractions
schema_type: TouristAttraction

# Item YAML → Schema.org mapping
en:
  name: "Eiffel Tower"           # → name
  description: "Iconic..."       # → description
  image: "/attraction.jpg"       # → image

# Root level
address:
  street: "Champ de Mars"        # → address.streetAddress
  city: "Paris"                  # → address.addressLocality
  country: "FR"                  # → address.addressCountry

geo:
  latitude: 48.8584              # → geo.latitude
  longitude: 2.2945              # → geo.longitude

opening_hours:                   # → openingHours
  - "Mo-Su 09:30-23:45"

rating:
  value: 4.7                     # → aggregateRating.ratingValue
  count: 150000                  # → aggregateRating.ratingCount
```

### Restaurant

```yaml
# _collection.yaml
collection_type: restaurants
schema_type: Restaurant

# Item YAML → Schema.org mapping
en:
  name: "La Trattoria"           # → name
  description: "Fine dining..."  # → description
  image: "/restaurant.jpg"       # → image

# Root level
cuisine:                         # → servesCuisine
  - "Italian"
  - "Mediterranean"

address:
  street: "123 Via Roma"         # → address.streetAddress
  city: "Rome"                   # → address.addressLocality
  country: "IT"                  # → address.addressCountry

telephone: "+39-06-1234567"      # → telephone
price_range: "$$"                # → priceRange

opening_hours:
  - "Mo-Sa 12:00-23:00"
  - "Su 12:00-22:00"

accepts_reservations: true       # → acceptsReservations

rating:
  value: 4.5
  count: 230
```

### Hotel

```yaml
# _collection.yaml
collection_type: hotels
schema_type: Hotel

# Item YAML → Schema.org mapping
en:
  name: "Grand Hotel"            # → name
  description: "Luxury..."       # → description
  image: "/hotel.jpg"            # → image

# Root level
address:
  street: "1 Park Avenue"
  city: "New York"
  country: "US"

star_rating: 5                   # → starRating.ratingValue
number_of_rooms: 200             # → numberOfRooms
price_range: "$$$$"              # → priceRange

check_in_time: "15:00"           # → checkinTime
check_out_time: "11:00"          # → checkoutTime

amenities:                       # → amenityFeature
  - "Free WiFi"
  - "Swimming Pool"
  - "Spa"
```

### Movie

```yaml
# _collection.yaml
collection_type: movies
schema_type: Movie

# Item YAML → Schema.org mapping
en:
  name: "The Matrix"             # → name
  description: "A computer..."   # → description
  image: "/movie-poster.jpg"     # → image

# Root level
director: "The Wachowskis"       # → director.name
actors:                          # → actor (array of Person)
  - "Keanu Reeves"
  - "Laurence Fishburne"

date_published: "1999-03-31"     # → datePublished
duration: "PT2H16M"              # → duration (ISO 8601)

genre:                           # → genre
  - "Action"
  - "Sci-Fi"

content_rating: "R"              # → contentRating

rating:
  value: 8.7                     # → aggregateRating.ratingValue
  count: 2000000                 # → aggregateRating.ratingCount
```

### VideoGame

```yaml
# _collection.yaml
collection_type: games
schema_type: VideoGame

# Item YAML → Schema.org mapping
en:
  name: "Cyberpunk 2077"         # → name
  description: "Open world..."   # → description
  image: "/game-cover.jpg"       # → image

# Root level
publisher: "CD Projekt"          # → publisher.name
developer: "CD Projekt Red"      # → author.name

date_published: "2020-12-10"     # → datePublished

genre:                           # → genre
  - "Action RPG"
  - "Open World"

game_platform:                   # → gamePlatform
  - "PC"
  - "PlayStation 5"
  - "Xbox Series X"

play_mode:                       # → playMode
  - "SinglePlayer"

content_rating: "M"              # → contentRating

rating:
  value: 7.0
  count: 50000
```

### Hospital

```yaml
# _collection.yaml
collection_type: hospitals
schema_type: Hospital

# Item YAML → Schema.org mapping
en:
  name: "Johns Hopkins"          # → name
  description: "World-class..."  # → description
  image: "/hospital.jpg"         # → image

# Root level
address:
  street: "1800 Orleans St"
  city: "Baltimore"
  country: "US"

telephone: "+1-410-955-5000"     # → telephone

medical_specialty:               # → medicalSpecialty
  - "Oncology"
  - "Cardiology"
  - "Neurology"

number_of_beds: 1162             # → numberOfBeds

opening_hours:                   # → openingHours
  - "Mo-Su 00:00-23:59"          # 24/7

rating:
  value: 4.8
  count: 5000
```

### CollegeOrUniversity

```yaml
# _collection.yaml
collection_type: universities
schema_type: CollegeOrUniversity

# Item YAML → Schema.org mapping
en:
  name: "MIT"                    # → name
  description: "Leading..."      # → description
  image: "/university.jpg"       # → image

# Root level
address:
  street: "77 Massachusetts Ave"
  city: "Cambridge"
  country: "US"

founding_date: "1861-04-10"      # → foundingDate
number_of_students: 11500        # → numberOfStudents

departments:                     # → department (array of Organization)
  - "Engineering"
  - "Computer Science"
  - "Physics"

alumni:                          # → alumni (array of Person)
  - "Buzz Aldrin"
  - "Kofi Annan"
```

### Car

```yaml
# _collection.yaml
collection_type: cars
schema_type: Car

# Item YAML → Schema.org mapping
en:
  name: "Tesla Model 3"          # → name
  description: "Electric..."     # → description
  image: "/car.jpg"              # → image

# Root level
brand: "Tesla"                   # → brand.name
model: "Model 3"                 # → model
model_date: "2024"               # → modelDate
color: "Red"                     # → color

vehicle_identification_number: "5YJ..." # → vehicleIdentificationNumber
mileage_from_odometer: 15000     # → mileageFromOdometer.value

fuel_type: "Electric"            # → fuelType
vehicle_transmission: "Automatic" # → vehicleTransmission
drive_wheel_configuration: "AWD" # → driveWheelConfiguration
number_of_doors: 4               # → numberOfDoors
seating_capacity: 5              # → seatingCapacity

price: 42990                     # → offers.price
currency: "USD"                  # → offers.priceCurrency
availability: "InStock"          # → offers.availability
item_condition: "NewCondition"   # → offers.itemCondition
```

---

## Google Rich Results Types (NEW - January 2026)

These types enable specific Google Rich Results features.

### ProfilePage (Author/Team Profiles)

```yaml
# _collection.yaml
collection_type: profiles
schema_type: ProfilePage

# Item YAML → Schema.org mapping
slug: jane-doe

en:
  name: "Jane Doe"               # → mainEntity.name
  bio: "Senior tech writer..."   # → mainEntity.description
  job_title: "Senior Writer"     # → mainEntity.jobTitle
  image: "/authors/jane.jpg"     # → mainEntity.image

# Optional interaction stats
interaction_stats:
  followers: 5000                # → mainEntity.interactionStatistic
  posts: 150

# Social profiles
social:
  twitter: "janedoe"             # → mainEntity.sameAs
  linkedin: "in/janedoe"
  github: "janedoe"

# Expertise areas
expertise:                       # → mainEntity.knowsAbout
  - "Python"
  - "Machine Learning"
```

### Dataset (Research Data)

```yaml
# _collection.yaml
collection_type: datasets
schema_type: Dataset

# Item YAML → Schema.org mapping
en:
  name: "Climate Data 2025"      # → name
  description: "Comprehensive..." # → description
  keywords:                      # → keywords
    - "climate"
    - "weather"

# Root level
date_published: "2026-01-15"     # → datePublished
license_url: "https://creativecommons.org/licenses/by/4.0/"  # → license

# Downloads/distributions
distribution:                    # → distribution
  - format: "CSV"                # → encodingFormat
    url: "/downloads/data.csv"   # → contentUrl
    size: "45MB"                 # → contentSize
  - format: "JSON"
    url: "/downloads/data.json"

# Coverage
temporal_coverage: "2025-01-01/2025-12-31"  # → temporalCoverage
spatial_coverage: "Global"       # → spatialCoverage

# Creator
creator:
  name: "Research Institute"     # → creator.name
  url: "https://institute.org"   # → creator.url

version: "1.0"                   # → version
measurement_technique: "Sensors" # → measurementTechnique
```

### DiscussionForumPosting (Forum Posts)

```yaml
# _collection.yaml
collection_type: forum
schema_type: DiscussionForumPosting

# Item YAML → Schema.org mapping
en:
  headline: "Best async patterns?" # → headline
  text: "I'm working on..."       # → articleBody

# Root level
date_published: "2026-01-10T14:30:00Z"  # → datePublished
author_slug: devuser42           # → author (references authors collection)

# Interaction stats
interaction_stats:
  likes: 42                      # → interactionStatistic (InteractionCounter)
  views: 1500
  shares: 5

comment_count: 15                # → commentCount

# Comments (optional - for server-rendered pages)
comments:                        # → comment
  - text: "Use asyncio..."
    author: "python_pro"
    date: "2026-01-10T15:00:00Z"
```

### QAPage (Q&A Content)

```yaml
# _collection.yaml
collection_type: questions
schema_type: QAPage

# Item YAML → Schema.org mapping
en:
  question: "How do I center a div?" # → mainEntity.name (Question)

# Root level
date_published: "2026-01-05T10:00:00Z"  # → mainEntity.dateCreated
author_slug: css_newbie          # → mainEntity.author
upvote_count: 150                # → mainEntity.upvoteCount

# Answers (required)
answers:                         # → mainEntity.suggestedAnswer / acceptedAnswer
  - text: "Use flexbox..."       # → Answer.text
    author: "css_expert"         # → Answer.author.name
    date: "2026-01-05T10:30:00Z" # → Answer.dateCreated
    upvotes: 200                 # → Answer.upvoteCount
    is_accepted: true            # → Move to acceptedAnswer
  - text: "CSS Grid also works..."
    author: "grid_fan"
    date: "2026-01-05T11:00:00Z"
    upvotes: 85
```

### EmployerAggregateRating (Employer Reviews)

```yaml
# _collection.yaml
collection_type: employers
schema_type: EmployerAggregateRating

# Item YAML → Schema.org mapping
en:
  name: "TechCorp Inc."          # → itemReviewed.name
  description: "Software company" # → itemReviewed.description

# Root level
employer_url: "https://techcorp.com"  # → itemReviewed.url
employer_logo: "/logos/techcorp.png"  # → itemReviewed.logo
industry: "Technology"           # → itemReviewed.industry

# Rating (required)
rating:
  value: 4.2                     # → ratingValue
  count: 1500                    # → reviewCount
  best: 5                        # → bestRating
  worst: 1                       # → worstRating

number_of_employees: "1000-5000" # → itemReviewed.numberOfEmployees

# Individual reviews (optional)
reviews:
  - rating: 5
    title: "Great work-life balance"  # → Review.headline
    pros: "Flexible hours..."    # → Review.positiveNotes
    cons: "Limited growth..."    # → Review.negativeNotes
    author: "Software Engineer"  # → Review.author.name
    date: "2026-01-10"           # → Review.datePublished
```

### VacationRental (Rental Listings)

```yaml
# _collection.yaml
collection_type: rentals
schema_type: VacationRental

# Item YAML → Schema.org mapping
en:
  name: "Beach Villa"            # → name
  description: "Stunning 4-bed..." # → description

# Root level (required fields)
identifier: "BV-123"             # → identifier (stable, unique ID)
latitude: 34.01234               # → geo.latitude (5+ decimals)
longitude: -118.49567            # → geo.longitude (5+ decimals)
max_occupancy: 8                 # → containsPlace.occupancy.value

# Images (minimum 8 for rich results!)
images:                          # → image
  - "/rentals/villa-1.jpg"
  - "/rentals/villa-2.jpg"
  - "/rentals/villa-3.jpg"
  - "/rentals/villa-4.jpg"
  - "/rentals/villa-5.jpg"
  - "/rentals/villa-6.jpg"
  - "/rentals/villa-7.jpg"
  - "/rentals/villa-8.jpg"

# Property type (optional)
property_type: "Villa"           # → additionalType (Apartment|Cabin|House|Villa|...)

# Address
address:
  street: "123 Ocean Drive"      # → address.streetAddress
  city: "Malibu"                 # → address.addressLocality
  region: "CA"                   # → address.addressRegion
  postal_code: "90265"           # → address.postalCode
  country: "US"                  # → address.addressCountry

# Room details
bedrooms: 4                      # → containsPlace.numberOfBedrooms
bathrooms: 3.5                   # → containsPlace.numberOfBathroomsTotal
beds: 6                          # → containsPlace.numberOfRooms

# Floor size
floor_size: 2500                 # → containsPlace.floorSize.value
floor_size_unit: "SQF"           # → containsPlace.floorSize.unitCode

# Amenities
amenities:                       # → containsPlace.amenityFeature
  - "WiFi"
  - "Pool"
  - "Hot Tub"
  - "Beach Access"

# Check-in/out times
checkin_time: "16:00"            # → checkinTime
checkout_time: "11:00"           # → checkoutTime

# Rating
rating:
  value: 4.9                     # → aggregateRating.ratingValue
  count: 127                     # → aggregateRating.reviewCount

# Host languages
host_languages:                  # → knowsLanguage
  - "English"
  - "Spanish"
```

### Speakable (Voice Assistant Content)

Speakable is added to Article or WebPage schemas, not as a standalone collection.

```yaml
# In page or article config
speakable:
  css_selectors:                 # → speakable.cssSelector
    - ".article-headline"
    - ".article-summary"
    - ".article-body p:first-of-type"
  # OR xpath:
  # xpath_selectors:
  #   - "/html/body/article/h1"
```

**Note:** Speakable is US English only (beta feature).

### PaywalledContent (Subscriptions)

Paywalled indicators are added to existing Article schemas.

```yaml
# In article/news config
paywall:
  is_paywalled: true             # → isAccessibleForFree: false
  free_preview_selectors:        # → hasPart.cssSelector
    - ".article-preview"
    - ".article-excerpt"

# For subscription-based sites
subscription:
  name: "Premium Membership"     # → offers.name
  price: 9.99                    # → offers.price
  currency: "USD"                # → offers.priceCurrency
  period: "month"                # → priceSpecification.billingDuration
  free_trial_days: 7             # → eligibleTransactionVolume

# For metered paywalls
metered:
  free_articles_per_month: 5     # Custom field for metering info
```

---

## Extended Schema Types (NEW January 2026)

For 12 new specialized schema domains supporting:
- Financial services (insurance, banking, loans)
- Legal services (attorneys, notaries, law firms)
- Civic/government organizations
- Religious places and institutions
- Broadcasting (radio/TV stations)
- Digital assets (3D models, archives, datasets)
- Commerce policies (returns, shipping)
- Visual art (paintings, sculptures, photography)
- Live content (live blogs, fact-checking)
- Property values (custom metadata, measurements)
- Product identification (barcodes, QR codes)
- Site navigation

**See: [EXTENDED-SCHEMAS.md](./EXTENDED-SCHEMAS.md)** - Comprehensive guide with YAML configuration examples for all 12 new domains.

---

## JSON-LD Library Reference

For complete schema type documentation and Python API reference, see:

- **[SCHEMA-ORG-COVERAGE.md](../../SCHEMA-ORG-COVERAGE.md)** - Full schema type list
- **[developer-guide/JSONLD-LIBRARY.md](../../developer-guide/JSONLD-LIBRARY.md)** - Python API reference
- **[EXTENDED-SCHEMAS.md](./EXTENDED-SCHEMAS.md)** - NEW: 12 specialized schema domains with examples

---

*Last updated: 2026-01-19*
