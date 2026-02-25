# JSON-LD Library Reference

> Complete reference for the ASTROFORGE JSON-LD Schema.org library.

---

## Overview

The JSON-LD library provides comprehensive Schema.org structured data generation for SEO optimization. It supports 160+ Schema.org types with a unified API, including all major Google Rich Results types.

---

## Library Location

```
src_py/jsonld/
├── __init__.py          # Main exports
├── base.py              # JsonLdBase class with utilities
├── builder.py           # JsonLdBuilder high-level API
├── id_generator.py      # @id generation utility
└── types/               # Schema type modules (36 files)
```

---

## Quick Start

### Using JsonLdBuilder (Recommended)

```python
from src_py.jsonld import JsonLdBuilder

# Initialize with site config
builder = JsonLdBuilder(site_config)

# Or with strings
builder = JsonLdBuilder.from_strings("https://example.com", "My Site")

# Build any schema type
schema = builder.build_for_schema_type(
    schema_type="BlogPosting",
    item=item_data,
    lang_content=lang_content,
    lang_code="en",
    url="/blog/post-slug/"
)

# Convert to JSON string
json_str = builder.to_json(schema)
```

### Using Individual Schema Classes

```python
from src_py.jsonld.types import PlaceSchema, EntertainmentSchema

# Initialize with domain and site name
place = PlaceSchema("https://example.com", "My Site")

# Build schema
schema = place.build_tourist_attraction(
    name="Eiffel Tower",
    description="Famous landmark"
)
```

---

## @id Linking System (NEW - January 2026)

The JSON-LD library now implements proper @id-based entity linking, enabling search engines to understand relationships between schemas across your site.

### Why @id Linking Matters

Without @id, search engines treat each schema as an isolated entity. With @id linking:
- Organization schema can be referenced from articles, pages, and products
- WebSite schema connects all pages in a site hierarchy
- BreadcrumbList links to WebPage for navigation context
- Authors can be referenced across multiple blog posts

### @id Naming Convention

| Entity Type | @id Pattern | Example |
|-------------|-------------|---------|
| Organization | `{site_domain}/#organization` | `https://example.com/#organization` |
| WebSite | `{site_domain}/#website` | `https://example.com/#website` |
| WebPage | `{canonical_url}#webpage` | `https://example.com/about/#webpage` |
| BreadcrumbList | `{canonical_url}#breadcrumbs` | `https://example.com/about/#breadcrumbs` |
| ListItem | `{canonical_url}#breadcrumb-{position}` | `https://example.com/about/#breadcrumb-1` |
| Person | `{author_url}#person` | `https://example.com/author/john/#person` |
| Article/BlogPosting | `{article_url}` (URL is the @id) | `https://example.com/blog/post/` |
| CollectionPage | `{collection_url}#collectionpage` | `https://example.com/blog/#collectionpage` |

### SchemaIdGenerator Class

```python
from src_py.jsonld.id_generator import SchemaIdGenerator

id_gen = SchemaIdGenerator("https://example.com")

# Generate @id values
org_id = id_gen.organization_id()     # https://example.com/#organization
site_id = id_gen.website_id()         # https://example.com/#website
page_id = id_gen.webpage_id("/about/")  # https://example.com/about/#webpage

# Generate reference objects for linking
org_ref = id_gen.organization_ref()   # {"@id": "https://example.com/#organization"}
site_ref = id_gen.website_ref()       # {"@id": "https://example.com/#website"}
```

### Schema Relationships

**Homepage generates 3 linked schemas:**
```
Organization (@id: .../#organization)
    ↓
WebSite (@id: .../#website, publisher: @id → Organization)
    ↓
WebPage (@id: .../#webpage, isPartOf: @id → WebSite, publisher: @id → Organization)
```

**Other pages generate linked schemas:**
```
WebPage (@id: .../#webpage)
├── isPartOf: @id → WebSite
├── publisher: @id → Organization
└── breadcrumb: @id → BreadcrumbList

BreadcrumbList (@id: .../#breadcrumbs)
└── itemListElement[]
    └── ListItem (@id: .../#breadcrumb-{n})
```

**Blog posts add article schema:**
```
WebPage (same as above)
BreadcrumbList (same as above)
BlogPosting (@id: article URL)
├── publisher: @id → Organization
└── mainEntityOfPage: @id → WebPage
```

### Homepage Schema Generation

```python
from src_py.jsonld import JsonLdBuilder

builder = JsonLdBuilder.from_strings("https://example.com", "My Site")

# Generate all homepage schemas in one call
homepage_schemas = builder.build_homepage_schemas(
    page_name="Home",
    page_description="Welcome to My Site",
    lang_code="en",
    org_name="My Company",
    org_url="https://example.com",
    # Optional: enable sitelinks search
    search_url_template="/search?q={search_term_string}"
)
# Returns: [Organization, WebSite, WebPage] all linked via @id
```

### Types Requiring @id (Validation)

These types MUST have @id for proper entity linking (validation error if missing):
- Organization
- LocalBusiness
- Restaurant
- WebPage
- WebSite
- BreadcrumbList

These types SHOULD have @id (validation warning if missing):
- Person
- Product
- Event
- Course
- Article
- BlogPosting
- CollectionPage

---

## Base Class: JsonLdBase

All schema classes inherit from `JsonLdBase`, which provides:

### Properties

| Property | Description |
|----------|-------------|
| `site_domain` | Full site domain with protocol |
| `site_name` | Name of the site |
| `id_gen` | SchemaIdGenerator instance for @id generation |

### Core Methods

| Method | Description |
|--------|-------------|
| `_create_base_schema(type)` | Create base schema with @context and @type |
| `_build_url(path)` | Convert relative path to absolute URL |
| `_add_if_present(dict, key, value)` | Add key only if value is not None |
| `_create_postal_address(**kwargs)` | Create PostalAddress schema |
| `_create_person(name, url, image)` | Create Person schema |
| `_create_organization(name, url, logo)` | Create Organization schema |

### Example Base Class Usage

```python
from src_py.jsonld.base import JsonLdBase

class MySchema(JsonLdBase):
    def build_my_type(self, name, **kwargs):
        schema = self._create_base_schema("MyType")
        schema["name"] = name
        self._add_if_present(schema, "description", kwargs.get("description"))
        return schema
```

---

## Schema Modules Reference

### Article Types (`article.py`)

```python
from src_py.jsonld.types import ArticleSchema

article = ArticleSchema(domain, name)
article.build_article(headline, url, lang_code, ...)
article.build_blog_posting(headline, url, lang_code, date_published, author_name, ...)
article.build_news_article(headline, url, lang_code, date_published, ...)
```

**Parameters:**
- `headline`: Article title (required)
- `url`: Article URL (required)
- `lang_code`: Language code (required)
- `date_published`: Publication date
- `author_name`: Author name
- `description`: Article excerpt
- `image`: Featured image URL
- `keywords`: List of keywords
- `article_section`: Category name

---

### Place Types (`place.py`)

```python
from src_py.jsonld.types import PlaceSchema

place = PlaceSchema(domain, name)
place.build_place(name, address, geo, ...)
place.build_tourist_attraction(name, description, address, ...)
place.build_accommodation(name, address, star_rating, ...)
place.build_civic_structure(name, structure_type, address, ...)
place.build_landmark(name, description, address, ...)
place.build_tourist_destination(name, description, ...)
```

**Common Parameters:**
- `name`: Place name (required)
- `address`: Dict with `street`, `city`, `postal_code`, `country`
- `geo`: Dict with `latitude`, `longitude`
- `opening_hours`: List of hours strings
- `rating_value`, `rating_count`: Ratings

---

### Action Types (`action.py`)

```python
from src_py.jsonld.types import ActionSchema

action = ActionSchema(domain, name)
action.build_search_action(target_url, query_input, ...)
action.build_view_action(target_url, name, ...)
action.build_subscribe_action(target_url, name, ...)
action.build_buy_action(target_url, seller, ...)
action.build_order_action(delivery_method, ...)
action.build_reserve_action(target_url, ...)
action.build_download_action(target_url, ...)
action.build_share_action(target_url, ...)
action.build_potential_action(action_type, target_url, ...)
```

**SearchAction Example:**
```python
schema = action.build_search_action(
    target_url="/search?q={search_term_string}",
    query_input="required name=search_term_string"
)
```

---

### Offer Types (`offer.py`)

```python
from src_py.jsonld.types import OfferSchema

offer = OfferSchema(domain, name)
offer.build_offer(price, currency, availability, ...)
offer.build_aggregate_offer(low_price, high_price, currency, ...)
offer.build_demand(name, availability, ...)
offer.build_price_specification(price, currency, ...)
offer.build_shipping_delivery_time(business_days, transit_time, ...)
offer.build_merchant_return_policy(name, return_policy_type, ...)
```

**Offer Example:**
```python
schema = offer.build_offer(
    price=99.99,
    currency="EUR",
    availability="InStock",
    price_valid_until="2026-12-31",
    item_condition="NewCondition"
)
```

---

### Media Types (`media.py`)

```python
from src_py.jsonld.types import MediaSchema

media = MediaSchema(domain, name)
media.build_media_object(name, content_url, media_type, ...)
media.build_image_object(name, content_url, width, height, ...)
media.build_video_object(name, content_url, duration, ...)
media.build_audio_object(name, content_url, duration, ...)
media.build_data_download(name, content_url, ...)
media.build_music_video_object(name, content_url, by_artist, ...)
media.build_3d_model(name, content_url, ...)
```

**VideoObject Example:**
```python
schema = media.build_video_object(
    name="Product Demo",
    content_url="/videos/demo.mp4",
    duration="PT5M30S",
    thumbnail_url="/images/thumb.jpg",
    upload_date="2026-01-15",
    description="See our product in action"
)
```

---

### Local Business Types (`local_business.py`)

```python
from src_py.jsonld.types import LocalBusinessSchema

business = LocalBusinessSchema(domain, name)
business.build_local_business(name, business_type, address, ...)
business.build_restaurant(name, cuisine, address, ...)
business.build_hotel(name, address, star_rating, ...)
business.build_store(name, store_type, address, ...)
business.build_health_and_beauty_business(name, business_type, ...)
business.build_sports_activity_location(name, sport_types, ...)
business.build_entertainment_business(name, business_type, ...)
business.build_professional_service(name, service_type, ...)
business.build_financial_service(name, service_type, ...)
business.build_real_estate_agent(name, address, ...)
business.build_travel_agency(name, address, ...)
```

**Restaurant Example:**
```python
schema = business.build_restaurant(
    name="La Trattoria",
    cuisine=["Italian", "Mediterranean"],
    address={"street": "123 Via Roma", "city": "Rome"},
    telephone="+39-06-1234567",
    price_range="$$",
    accepts_reservations=True,
    serves_cuisine="Italian",
    rating_value=4.5,
    rating_count=230
)
```

---

### Entertainment Types (`entertainment.py`)

```python
from src_py.jsonld.types import EntertainmentSchema

entertainment = EntertainmentSchema(domain, name)
entertainment.build_movie(name, director, actors, ...)
entertainment.build_tv_series(name, start_date, number_of_seasons, ...)
entertainment.build_tv_episode(name, episode_number, season_number, part_of_series, ...)
entertainment.build_music_recording(name, by_artist, duration, ...)
entertainment.build_music_album(name, by_artist, tracks, ...)
entertainment.build_video_game(name, game_platform, publisher, ...)
entertainment.build_podcast(name, author, ...)
entertainment.build_podcast_episode(name, part_of_series, ...)
```

**Movie Example:**
```python
schema = entertainment.build_movie(
    name="The Matrix",
    director="The Wachowskis",
    actors=["Keanu Reeves", "Laurence Fishburne"],
    date_published="1999-03-31",
    duration="PT2H16M",
    genre=["Action", "Sci-Fi"],
    content_rating="R",
    rating_value=8.7,
    rating_count=2000000
)
```

---

### Educational Types (`educational.py`)

```python
from src_py.jsonld.types import EducationalSchema

edu = EducationalSchema(domain, name)
edu.build_educational_organization(name, org_type, address, ...)
edu.build_school(name, school_type, address, ...)
edu.build_college_or_university(name, address, departments, ...)
edu.build_learning_resource(name, url, educational_level, ...)
edu.build_quiz(name, url, educational_level, ...)
edu.build_syllabus(name, url, course_name, ...)
edu.build_educational_occupational_credential(name, credential_category, ...)
```

**University Example:**
```python
schema = edu.build_college_or_university(
    name="MIT",
    address={"city": "Cambridge", "country": "USA"},
    number_of_students=11500,
    departments=["Engineering", "Computer Science"],
    founding_date="1861-04-10"
)
```

---

### Medical Types (`medical.py`)

```python
from src_py.jsonld.types import MedicalSchema

medical = MedicalSchema(domain, name)
medical.build_medical_organization(name, org_type, address, ...)
medical.build_hospital(name, address, medical_specialty, ...)
medical.build_physician(name, address, medical_specialty, ...)
medical.build_dentist(name, address, ...)
medical.build_pharmacy(name, address, ...)
medical.build_drug(name, non_proprietary_name, active_ingredient, ...)
medical.build_medical_condition(name, sign_or_symptom, possible_treatment, ...)
medical.build_medical_procedure(name, procedure_type, body_location, ...)
medical.build_medical_test(name, test_type, used_to_diagnose, ...)
medical.build_medical_device(name, intended_use, ...)
medical.build_medical_study(name, health_condition, ...)
medical.build_medical_web_page(name, url, medical_audience, ...)
```

**Hospital Example:**
```python
schema = medical.build_hospital(
    name="Johns Hopkins Hospital",
    address={"city": "Baltimore", "country": "USA"},
    medical_specialty=["Oncology", "Cardiology"],
    telephone="+1-410-955-5000",
    number_of_beds=1162
)
```

---

### Vehicle Types (`vehicle.py`)

```python
from src_py.jsonld.types import VehicleSchema

vehicle = VehicleSchema(domain, name)
vehicle.build_vehicle(name, vehicle_type, brand, model, ...)
vehicle.build_car(name, brand, model, fuel_type, ...)
vehicle.build_motorcycle(name, brand, model, ...)
vehicle.build_bus_or_coach(name, seating_capacity, ...)
vehicle.build_motorized_bicycle(name, brand, ...)
vehicle.build_boat(name, brand, length, ...)
vehicle.build_rv_or_motor_home(name, brand, number_of_beds, ...)
vehicle.build_vehicle_listing(vehicles, name, ...)
```

**Car Example:**
```python
schema = vehicle.build_car(
    name="Tesla Model 3",
    brand="Tesla",
    model="Model 3",
    model_date="2024",
    color="Red",
    fuel_type="Electric",
    mileage_from_odometer=15000,
    price=42990,
    currency="USD",
    availability="InStock"
)
```

---

## Google Rich Results Types (NEW - January 2026)

The following schema types are specifically designed for Google Rich Results eligibility.

### ProfilePage Types (`profile_page.py`)

For author pages, team member profiles, and social profiles.

```python
from src_py.jsonld.types import ProfilePageSchema

profile = ProfilePageSchema(domain, name)
profile.build_profile_page(url, name, ...)
profile.build_author_profile_page(url, author_name, bio, ...)
profile.build_team_member_profile(url, name, job_title, ...)
```

**Parameters:**
- `url`: Profile page URL (required)
- `name`: Person's name (required)
- `image`: Profile photo URL
- `description` / `bio`: About text
- `same_as`: List of social profile URLs
- `expertise_areas`: List of expertise topics
- `interaction_statistic`: Dict with followers, posts counts
- `works_for`: Organization name

**Author Profile Example:**
```python
schema = profile.build_author_profile_page(
    url="/author/jane-doe/",
    author_name="Jane Doe",
    bio="Senior tech writer with 10 years of experience",
    image="/images/authors/jane.jpg",
    same_as=[
        "https://twitter.com/janedoe",
        "https://linkedin.com/in/janedoe"
    ],
    expertise_areas=["Python", "Machine Learning", "Data Science"],
    interaction_statistic={
        "followers": 5000,
        "posts": 150,
        "interactions": 25000
    }
)
```

---

### Dataset Types (`dataset.py`)

For research data, downloadable datasets, and data catalogs. Enables Google Dataset Search.

```python
from src_py.jsonld.types import DatasetSchema

dataset = DatasetSchema(domain, name)
dataset.build_dataset(url, name, description, ...)
dataset.build_dataset_from_item(item_data, lang_code)
dataset.build_data_catalog(url, name, datasets, ...)
```

**Parameters:**
- `url`: Dataset page URL (required)
- `name`: Dataset title (required)
- `description`: Dataset description (required)
- `distribution`: List of download options (format, url, size)
- `keywords`: List of keywords/tags
- `license_url`: License URL (e.g., Creative Commons)
- `temporal_coverage`: Time period of data
- `spatial_coverage`: Geographic area of data
- `creator_name`, `creator_url`: Dataset creator
- `publisher_name`: Publishing organization
- `version`: Dataset version
- `date_published`, `date_modified`: Dates
- `measurement_technique`: How data was collected
- `variable_measured`: What variables are included

**Dataset Example:**
```python
schema = dataset.build_dataset(
    url="/datasets/climate-data-2025/",
    name="Global Climate Data 2025",
    description="Comprehensive climate measurements from 500+ weather stations",
    distribution=[
        {
            "format": "CSV",
            "url": "/downloads/climate-2025.csv",
            "size": "45MB"
        },
        {
            "format": "JSON",
            "url": "/downloads/climate-2025.json",
            "size": "52MB"
        }
    ],
    keywords=["climate", "weather", "temperature", "precipitation"],
    license_url="https://creativecommons.org/licenses/by/4.0/",
    temporal_coverage="2025-01-01/2025-12-31",
    spatial_coverage="Global",
    creator_name="Climate Research Institute",
    date_published="2026-01-15",
    measurement_technique="Automated weather station sensors"
)
```

---

### DiscussionForum Types (`discussion_forum.py`)

For forum posts, threads, and social media content. Enables rich results for discussion content.

```python
from src_py.jsonld.types import DiscussionForumSchema

forum = DiscussionForumSchema(domain, name)
forum.build_discussion_forum_posting(url, headline, text, ...)
forum.build_forum_thread(url, headline, posts, ...)
forum.build_social_media_post(url, text, author_name, ...)
```

**Parameters:**
- `url`: Post URL (required)
- `headline`: Post title (required)
- `text`: Post content (required)
- `date_published`: Publication date
- `author_name`, `author_url`: Post author
- `comment_count`: Number of replies
- `comments`: List of comment dicts with text, author, date
- `interaction_statistic`: Dict with likes, views, shares

**Forum Post Example:**
```python
schema = forum.build_discussion_forum_posting(
    url="/forum/thread/123/",
    headline="Best practices for async Python?",
    text="I'm working on a project and need advice on async patterns...",
    date_published="2026-01-10T14:30:00Z",
    author_name="devuser42",
    author_url="/users/devuser42/",
    comment_count=15,
    interaction_statistic={
        "likes": 42,
        "views": 1500
    }
)
```

---

### QAPage Types (`qa_page.py`)

For Q&A content like StackOverflow-style pages. Shows question/answer in search results.

```python
from src_py.jsonld.types import QAPageSchema

qa = QAPageSchema(domain, name)
qa.build_qa_page(url, question_text, answers, ...)
qa.build_qa_from_item(item_data, lang_code)
qa.build_support_question(url, question_text, answer_text, ...)
qa.build_community_question(url, question_text, answers, ...)
```

**Parameters:**
- `url`: Question page URL (required)
- `question_text`: The question (required)
- `answers`: List of answer dicts (required)
- `author_name`, `author_url`: Question author
- `date_published`: When question was posted
- `upvote_count`: Question upvotes
- Each answer dict:
  - `text`: Answer content (required)
  - `author_name`: Answerer's name
  - `date_published`: Answer date
  - `upvote_count`: Answer upvotes
  - `is_accepted`: Boolean for accepted answer

**Q&A Example:**
```python
schema = qa.build_qa_page(
    url="/questions/12345/",
    question_text="How do I center a div in CSS?",
    author_name="css_newbie",
    date_published="2026-01-05T10:00:00Z",
    upvote_count=150,
    answers=[
        {
            "text": "Use flexbox: display: flex; justify-content: center; align-items: center;",
            "author_name": "css_expert",
            "date_published": "2026-01-05T10:30:00Z",
            "upvote_count": 200,
            "is_accepted": True
        },
        {
            "text": "You can also use CSS Grid with place-items: center;",
            "author_name": "grid_fan",
            "date_published": "2026-01-05T11:00:00Z",
            "upvote_count": 85
        }
    ]
)
```

---

### EmployerRating Types (`employer_rating.py`)

For job board sites showing employer reviews and ratings.

```python
from src_py.jsonld.types import EmployerRatingSchema

employer = EmployerRatingSchema(domain, name)
employer.build_employer_aggregate_rating(employer_name, rating_value, review_count, ...)
employer.build_employer_page(url, employer_name, rating_value, ...)
employer.build_employer_from_item(item_data, lang_code)
```

**Parameters:**
- `employer_name`: Company name (required)
- `rating_value`: Average rating (required)
- `review_count`: Number of reviews (required)
- `best_rating`: Maximum rating (default: 5)
- `worst_rating`: Minimum rating (default: 1)
- `employer_url`: Company website
- `employer_logo`: Company logo URL
- `industry`: Industry/sector
- `number_of_employees`: Employee count or range
- `reviews`: List of individual review dicts

**Employer Rating Example:**
```python
schema = employer.build_employer_page(
    url="/companies/techcorp/",
    employer_name="TechCorp Inc.",
    rating_value=4.2,
    review_count=1500,
    employer_url="https://techcorp.com",
    employer_logo="/images/logos/techcorp.png",
    industry="Technology",
    number_of_employees="1000-5000",
    reviews=[
        {
            "rating": 5,
            "title": "Great work-life balance",
            "pros": "Flexible hours, remote work options",
            "cons": "Could have more career development programs",
            "author": "Software Engineer",
            "date": "2026-01-10"
        }
    ]
)
```

---

### VacationRental Types (`vacation_rental.py`)

For vacation rental listings (Airbnb-style). Requires minimum 8 images.

```python
from src_py.jsonld.types import VacationRentalSchema

rental = VacationRentalSchema(domain, name)
rental.build_vacation_rental(url, name, identifier, latitude, longitude, images, max_occupancy, ...)
rental.build_vacation_rental_from_item(item_data, lang_code)
rental.build_rental_listing(url, rentals, ...)
```

**Property Types:**
`Apartment`, `Cabin`, `Chalet`, `Condominium`, `Cottage`, `House`, `Loft`, `Room`, `Studio`, `Suite`, `Townhouse`, `Villa`

**Parameters:**
- `url`: Listing page URL (required)
- `name`: Property name (required)
- `identifier`: Unique stable ID (required)
- `latitude`, `longitude`: Location with 5+ decimal precision (required)
- `images`: List of 8+ image URLs (required for rich results)
- `max_occupancy`: Maximum guest count (required)
- `property_type`: One of the property types above
- `description`: Property overview
- `address`: Dict with street, city, region, postal_code, country
- `num_bedrooms`, `num_bathrooms`, `num_beds`: Room counts
- `floor_size`: Dict with value and unit (sqft/sqm)
- `amenities`: List of amenity names
- `checkin_time`, `checkout_time`: Times (ISO 8601)
- `rating_value`, `review_count`: Rating data

**Vacation Rental Example:**
```python
schema = rental.build_vacation_rental(
    url="/rentals/beach-villa-123/",
    name="Oceanfront Beach Villa",
    identifier="BV-123",
    latitude=34.01234,
    longitude=-118.49567,
    images=[
        "/images/rentals/villa-1.jpg",
        "/images/rentals/villa-2.jpg",
        # ... (minimum 8 images required)
    ],
    max_occupancy=8,
    property_type="Villa",
    description="Stunning 4-bedroom villa with private beach access",
    address={
        "street": "123 Ocean Drive",
        "city": "Malibu",
        "region": "CA",
        "postal_code": "90265",
        "country": "US"
    },
    num_bedrooms=4,
    num_bathrooms=3.5,
    amenities=["WiFi", "Pool", "Hot Tub", "Beach Access", "Parking"],
    checkin_time="16:00",
    checkout_time="11:00",
    rating_value=4.9,
    review_count=127
)
```

---

### Speakable Types (`speakable.py`)

For content suitable for voice assistants (Google Assistant). US English only, beta feature.

```python
from src_py.jsonld.types import SpeakableSchema

speakable = SpeakableSchema(domain, name)
speakable.build_speakable_article(url, headline, date_published, ...)
speakable.build_speakable_webpage(url, name, ...)
speakable.build_speakable_news_article(url, headline, date_published, ...)
speakable.create_speakable_specification(css_selectors, xpath_selectors)
speakable.add_speakable_to_schema(schema, css_selectors, xpath_selectors)
```

**Parameters:**
- `url`: Page URL (required)
- `headline` / `name`: Title (required)
- `date_published`: Publication date
- `css_selectors`: List of CSS selectors for speakable content
- `xpath_selectors`: List of XPath expressions (alternative to CSS)
- Standard article fields: author, image, description

**Speakable Article Example:**
```python
schema = speakable.build_speakable_article(
    url="/news/tech-announcement/",
    headline="Major Tech Company Announces New AI Features",
    date_published="2026-01-17T09:00:00Z",
    css_selectors=[
        ".article-headline",
        ".article-summary",
        ".article-body p:first-of-type"
    ],
    author_name="Tech Reporter",
    description="Summary of the announcement and its implications",
    image="/images/news/tech-ai.jpg"
)
```

**Adding Speakable to Existing Schema:**
```python
# Add speakable to any Article or WebPage schema
existing_article = article_schema.build_article(...)
speakable.add_speakable_to_schema(
    existing_article,
    css_selectors=[".summary", ".intro"]
)
```

---

### PaywalledContent Types (`paywalled.py`)

For subscription/paywalled content. Indicates which content is free vs paid.

```python
from src_py.jsonld.types import PaywalledContentSchema

paywalled = PaywalledContentSchema(domain, name)
paywalled.build_paywalled_article(url, headline, date_published, ...)
paywalled.build_paywalled_news_article(url, headline, date_published, ...)
paywalled.build_subscription_content(url, name, ...)
paywalled.build_metered_content(url, headline, date_published, ...)
paywalled.mark_as_paywalled(schema, free_section_selectors)
paywalled.mark_as_free(schema)
```

**Parameters:**
- `url`: Article URL (required)
- `headline`: Title (required)
- `date_published`: Publication date (required)
- `free_section_css_selectors`: CSS selectors for free preview content
- `free_section_xpath`: XPath for free content
- Standard article fields: author, image, description

**For Subscription Content:**
- `requires_subscription`: Whether subscription is needed
- `subscription_name`: Tier name
- `subscription_price`: Monthly/periodic price
- `subscription_currency`: Currency code
- `subscription_period`: Billing period (month, year)
- `has_free_trial`, `free_trial_days`: Trial info

**Paywalled Article Example:**
```python
schema = paywalled.build_paywalled_article(
    url="/premium/deep-analysis/",
    headline="In-Depth Market Analysis: Q1 2026",
    date_published="2026-01-15T08:00:00Z",
    free_section_css_selectors=[
        ".article-preview",
        ".article-excerpt"
    ],
    author_name="Market Analyst",
    description="Comprehensive analysis of Q1 market trends",
    article_body_preview="Markets showed strong growth in Q1 2026..."
)
```

**Subscription Content Example:**
```python
schema = paywalled.build_subscription_content(
    url="/premium/exclusive-report/",
    name="Exclusive Industry Report",
    requires_subscription=True,
    subscription_name="Premium Membership",
    subscription_price=9.99,
    subscription_currency="USD",
    subscription_period="month",
    has_free_trial=True,
    free_trial_days=7
)
```

**Metered Paywall Example:**
```python
schema = paywalled.build_metered_content(
    url="/articles/tech-news/",
    headline="Latest Tech News Roundup",
    date_published="2026-01-17T10:00:00Z",
    free_articles_per_month=5,  # Users get 5 free articles/month
    author_name="Tech Writer"
)
```

---

## SCHEMA_TYPE_MAP Reference

The `SCHEMA_TYPE_MAP` in `builder.py` maps Schema.org types to internal handlers:

```python
SCHEMA_TYPE_MAP = {
    # Articles
    "BlogPosting": "blog_posting",
    "Article": "article",
    "NewsArticle": "news_article",

    # Commerce
    "Product": "product",
    "Offer": "offer",
    "AggregateOffer": "aggregate_offer",

    # Events & Courses
    "Event": "event",
    "Course": "course",
    "JobPosting": "job_posting",

    # Places
    "Place": "place",
    "TouristAttraction": "tourist_attraction",
    "Accommodation": "accommodation",

    # Local Business
    "LocalBusiness": "local_business",
    "Restaurant": "restaurant",
    "Hotel": "hotel",
    "Store": "store",

    # Media
    "MediaObject": "media_object",
    "VideoObject": "video_object",
    "ImageObject": "image_object",

    # Entertainment
    "Movie": "movie",
    "TVSeries": "tv_series",
    "MusicRecording": "music_recording",
    "VideoGame": "video_game",

    # Educational
    "EducationalOrganization": "educational_organization",
    "CollegeOrUniversity": "college_or_university",
    "LearningResource": "learning_resource",

    # Medical
    "Hospital": "hospital",
    "Physician": "physician",
    "Drug": "drug",

    # Vehicle
    "Vehicle": "vehicle",
    "Car": "car",
    "Motorcycle": "motorcycle",

    # Google Rich Results (NEW - January 2026)
    "ProfilePage": "profile_page",
    "Dataset": "dataset",
    "DiscussionForumPosting": "discussion_forum_posting",
    "QAPage": "qa_page",
    "EmployerAggregateRating": "employer_aggregate_rating",
    "VacationRental": "vacation_rental",
    "Speakable": "speakable",
    "PaywalledContent": "paywalled_content",

    # ... and 80+ more types
}
```

---

## Adding New Schema Types

### 1. Create or Update Module

```python
# src_py/jsonld/types/my_schema.py
from typing import Any, Dict, Optional
from ..base import JsonLdBase

class MySchema(JsonLdBase):
    """Generate MyType-related JSON-LD schemas."""

    def build_my_type(
        self,
        name: str,
        description: Optional[str] = None,
        # ... more parameters
    ) -> Dict[str, Any]:
        """Build a MyType schema."""
        schema = self._create_base_schema("MyType")
        schema["name"] = name
        self._add_if_present(schema, "description", description)
        return schema
```

### 2. Update builder.py

```python
# Add import
from .types.my_schema import MySchema

# Add to SCHEMA_TYPE_MAP
SCHEMA_TYPE_MAP = {
    # ...
    "MyType": "my_type",
}

# Add initialization in __init__
self._my_schema = MySchema(self.site_domain, self.site_name)
```

### 3. Update types/__init__.py

```python
from .my_schema import MySchema

__all__ = [
    # ...
    "MySchema",
]
```

---

## Best Practices

### 1. Always Use ISO 8601 for Durations

```python
# Correct
duration="PT2H30M"  # 2 hours 30 minutes

# Incorrect
duration="2.5 hours"
```

### 2. Use Proper Address Format

```python
address={
    "street": "123 Main St",      # streetAddress
    "city": "New York",           # addressLocality
    "postal_code": "10001",       # postalCode
    "country": "US"               # addressCountry
}
```

### 3. Include Geo Coordinates for Places

```python
geo={
    "latitude": 40.7128,
    "longitude": -74.0060
}
```

### 4. Always Clean None Values

```python
json_str = builder.to_json(schema)  # Automatically removes None values
```

---

## Testing Schemas

```python
# Test import and basic usage
from src_py.jsonld import JsonLdBuilder
from src_py.jsonld.types import PlaceSchema, EntertainmentSchema

# Create builder
builder = JsonLdBuilder.from_strings("https://example.com", "Test")

# Test schema generation
place = PlaceSchema("https://example.com", "Test")
result = place.build_tourist_attraction(name="Test Place")
print(result)  # Should have @context, @type, name
```

---

*Last updated: 2026-01-17*
