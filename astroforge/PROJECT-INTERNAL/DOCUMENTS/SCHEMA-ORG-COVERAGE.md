# Schema.org Coverage Report

**Last Updated:** 2026-01-17
**Framework:** AstroForge

This document provides a comprehensive overview of Schema.org structured data support in the AstroForge framework.

---

## Executive Summary

| Metric | Count |
|--------|-------|
| **Schema.org Types Registered** | 160+ |
| **JSON-LD Builder Methods** | 120+ |
| **Section Components with Structured Data** | 22 |
| **Page-Level Schema Types** | 23 |
| **Collection Item Types** | 30+ |
| **Schema Modules** | 36 |

---

## JSON-LD Library Location

The comprehensive JSON-LD library is located at:

```
src_py/jsonld/
├── __init__.py          # Main exports (JsonLdBuilder)
├── base.py              # Base class with shared utilities
├── builder.py           # High-level API and type routing
├── id_generator.py      # @id generation for entity linking
└── types/               # Schema type modules
    ├── action.py        # Action, SearchAction, ViewAction, etc.
    ├── article.py       # Article, BlogPosting, NewsArticle
    ├── book.py          # Book
    ├── breadcrumbs.py   # BreadcrumbList
    ├── collection.py    # CollectionPage, ItemList
    ├── course.py        # Course, CourseInstance
    ├── creative_work.py # CreativeWork, portfolio items
    ├── dataset.py       # Dataset, DataCatalog (NEW)
    ├── discussion_forum.py # DiscussionForumPosting (NEW)
    ├── educational.py   # EducationalOrganization, School, LearningResource
    ├── employer_rating.py # EmployerAggregateRating (NEW)
    ├── entertainment.py # Movie, TVSeries, MusicRecording, VideoGame
    ├── event.py         # Event, BusinessEvent, EducationEvent
    ├── faq.py           # FAQPage, Question, Answer
    ├── food.py          # Recipe, Menu, MenuItem
    ├── howto.py         # HowTo, HowToStep
    ├── job.py           # JobPosting
    ├── local_business.py # Restaurant, Hotel, Store, etc.
    ├── media.py         # MediaObject, VideoObject, AudioObject
    ├── medical.py       # Hospital, Physician, Drug, MedicalCondition
    ├── offer.py         # Offer, AggregateOffer, PriceSpecification
    ├── organization.py  # Organization, LocalBusiness
    ├── paywalled.py     # Paywalled/Subscription content (NEW)
    ├── person.py        # Person
    ├── place.py         # Place, TouristAttraction, Accommodation
    ├── pricing.py       # Pricing tables
    ├── product.py       # Product
    ├── profile_page.py  # ProfilePage (NEW)
    ├── qa_page.py       # QAPage, Question, Answer (NEW)
    ├── review.py        # Review, AggregateRating
    ├── service.py       # Service
    ├── software.py      # SoftwareApplication
    ├── speakable.py     # Speakable for voice assistants (NEW)
    ├── vacation_rental.py # VacationRental, LodgingBusiness (NEW)
    ├── vehicle.py       # Vehicle, Car, Motorcycle, Boat
    └── webpage.py       # WebPage, WebSite
```

---

## Schema.org Types by Category

### Core Types

| Module | Schema Types | Builder Methods |
|--------|--------------|-----------------|
| `webpage.py` | WebPage, WebSite | `build_webpage()`, `build_website()` |
| `organization.py` | Organization, LocalBusiness | `build_organization()`, `build_local_business()` |
| `person.py` | Person | `build_person()`, `build_author()` |
| `breadcrumbs.py` | BreadcrumbList, ListItem | `build_breadcrumb_list()` |
| `collection.py` | CollectionPage, ItemList | `build_collection_page()` |

### @id Entity Linking (NEW - January 2026)

All core types now include proper @id identifiers for entity linking:

| Type | @id Pattern | Linking |
|------|-------------|---------|
| Organization | `{domain}/#organization` | Referenced by WebSite, WebPage, articles |
| WebSite | `{domain}/#website` | Referenced by all WebPage entities |
| WebPage | `{url}#webpage` | References WebSite, Organization, BreadcrumbList |
| BreadcrumbList | `{url}#breadcrumbs` | Referenced by WebPage |
| Person | `{url}#person` | Referenced by articles as author |
| BlogPosting | `{article_url}` | References WebPage as mainEntityOfPage |

**Homepage Schema Structure:**
```json
[
  {"@type": "Organization", "@id": "https://example.com/#organization", ...},
  {"@type": "WebSite", "@id": "https://example.com/#website", "publisher": {"@id": ".../#organization"}},
  {"@type": "WebPage", "@id": "https://example.com/#webpage", "isPartOf": {"@id": ".../#website"}}
]
```

---

### Content Types

| Module | Schema Types | Builder Methods |
|--------|--------------|-----------------|
| `article.py` | Article, BlogPosting, NewsArticle | `build_article()`, `build_blog_posting()`, `build_news_article()` |
| `creative_work.py` | CreativeWork | `build_portfolio_item()` |
| `book.py` | Book | `build_book()` |
| `faq.py` | FAQPage, Question, Answer | `build_faq_page()` |
| `howto.py` | HowTo, HowToStep | `build_howto()` |
| `review.py` | Review, AggregateRating | `build_review()`, `build_aggregate_rating()` |

### Commerce Types

| Module | Schema Types | Builder Methods |
|--------|--------------|-----------------|
| `product.py` | Product | `build_product()` |
| `offer.py` | Offer, AggregateOffer, Demand, PriceSpecification, MerchantReturnPolicy | `build_offer()`, `build_aggregate_offer()`, `build_price_specification()`, `build_merchant_return_policy()` |
| `service.py` | Service | `build_service()` |
| `pricing.py` | Offer (tables) | `build_pricing_table()` |

### Event & Course Types

| Module | Schema Types | Builder Methods |
|--------|--------------|-----------------|
| `event.py` | Event, BusinessEvent, EducationEvent | `build_event()` |
| `course.py` | Course, CourseInstance | `build_course()` |
| `job.py` | JobPosting | `build_job_posting()` |

### Food & Recipe Types

| Module | Schema Types | Builder Methods |
|--------|--------------|-----------------|
| `food.py` | Recipe, Menu, MenuSection, MenuItem, NutritionInformation | `build_recipe()`, `build_menu()` |

### Software Types

| Module | Schema Types | Builder Methods |
|--------|--------------|-----------------|
| `software.py` | SoftwareApplication, WebApplication, MobileApplication | `build_software_application()` |

---

## Extended Schema Types (NEW - January 2026)

### Place Types (`place.py`)

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| Place | `build_place()` | Generic locations |
| TouristAttraction | `build_tourist_attraction()` | Tourist sites, landmarks |
| Accommodation | `build_accommodation()` | Hotels, rentals, B&Bs |
| CivicStructure | `build_civic_structure()` | Government buildings, airports |
| LandmarksOrHistoricalBuildings | `build_landmark()` | Historic sites |
| TouristDestination | `build_tourist_destination()` | Travel destinations |

**Example:**
```python
from src_py.jsonld.types import PlaceSchema

place = PlaceSchema(site_domain, site_name)
schema = place.build_tourist_attraction(
    name="Eiffel Tower",
    description="Iconic iron lattice tower in Paris",
    address={"city": "Paris", "country": "France"},
    geo={"latitude": 48.8584, "longitude": 2.2945},
    opening_hours=["Mo-Su 09:30-23:45"],
    rating_value=4.7,
    rating_count=150000
)
```

---

### Action Types (`action.py`)

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| SearchAction | `build_search_action()` | Site search functionality |
| ViewAction | `build_view_action()` | View content actions |
| SubscribeAction | `build_subscribe_action()` | Newsletter/subscription |
| BuyAction | `build_buy_action()` | Purchase actions |
| OrderAction | `build_order_action()` | Order placement |
| ReserveAction | `build_reserve_action()` | Reservations/bookings |
| DownloadAction | `build_download_action()` | File downloads |
| ShareAction | `build_share_action()` | Social sharing |

**Example:**
```python
from src_py.jsonld.types import ActionSchema

action = ActionSchema(site_domain, site_name)
schema = action.build_search_action(
    target_url="/search?q={search_term_string}",
    query_input="required name=search_term_string"
)
```

---

### Media Types (`media.py`)

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| MediaObject | `build_media_object()` | Generic media |
| ImageObject | `build_image_object()` | Images with metadata |
| VideoObject | `build_video_object()` | Videos with full metadata |
| AudioObject | `build_audio_object()` | Audio files/podcasts |
| DataDownload | `build_data_download()` | Downloadable files |
| MusicVideoObject | `build_music_video_object()` | Music videos |
| 3DModel | `build_3d_model()` | 3D model files |

**Example:**
```python
from src_py.jsonld.types import MediaSchema

media = MediaSchema(site_domain, site_name)
schema = media.build_video_object(
    name="Product Demo",
    content_url="/videos/demo.mp4",
    description="See our product in action",
    duration="PT5M30S",
    thumbnail_url="/images/demo-thumb.jpg",
    upload_date="2026-01-15"
)
```

---

### Local Business Types (`local_business.py`)

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| Restaurant | `build_restaurant()` | Restaurants, cafes |
| Hotel | `build_hotel()` | Hotels, motels |
| Store | `build_store()` | Retail stores |
| HealthAndBeautyBusiness | `build_health_and_beauty_business()` | Spas, salons |
| SportsActivityLocation | `build_sports_activity_location()` | Gyms, sports facilities |
| EntertainmentBusiness | `build_entertainment_business()` | Theaters, cinemas |
| ProfessionalService | `build_professional_service()` | Law offices, accountants |
| FinancialService | `build_financial_service()` | Banks, credit unions |
| RealEstateAgent | `build_real_estate_agent()` | Real estate agencies |
| TravelAgency | `build_travel_agency()` | Travel agencies |

**Example:**
```python
from src_py.jsonld.types import LocalBusinessSchema

business = LocalBusinessSchema(site_domain, site_name)
schema = business.build_restaurant(
    name="La Trattoria",
    cuisine=["Italian", "Mediterranean"],
    address={"street": "123 Main St", "city": "Rome"},
    telephone="+39-06-1234567",
    price_range="$$",
    accepts_reservations=True,
    rating_value=4.5,
    rating_count=230
)
```

---

### Entertainment Types (`entertainment.py`)

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| Movie | `build_movie()` | Films |
| TVSeries | `build_tv_series()` | TV shows |
| TVEpisode | `build_tv_episode()` | Individual episodes |
| MusicRecording | `build_music_recording()` | Songs/tracks |
| MusicAlbum | `build_music_album()` | Music albums |
| VideoGame | `build_video_game()` | Video games |
| PodcastSeries | `build_podcast()` | Podcast shows |
| PodcastEpisode | `build_podcast_episode()` | Podcast episodes |

**Example:**
```python
from src_py.jsonld.types import EntertainmentSchema

entertainment = EntertainmentSchema(site_domain, site_name)
schema = entertainment.build_movie(
    name="The Matrix",
    director="The Wachowskis",
    actors=["Keanu Reeves", "Laurence Fishburne"],
    date_published="1999-03-31",
    duration="PT2H16M",
    genre=["Action", "Sci-Fi"],
    rating_value=8.7,
    rating_count=2000000
)
```

---

### Educational Types (`educational.py`)

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| EducationalOrganization | `build_educational_organization()` | Schools, universities |
| School | `build_school()` | K-12 schools |
| CollegeOrUniversity | `build_college_or_university()` | Higher education |
| LearningResource | `build_learning_resource()` | Educational content |
| Quiz | `build_quiz()` | Quizzes, tests |
| Syllabus | `build_syllabus()` | Course syllabi |
| EducationalOccupationalCredential | `build_educational_occupational_credential()` | Degrees, certificates |

**Example:**
```python
from src_py.jsonld.types import EducationalSchema

edu = EducationalSchema(site_domain, site_name)
schema = edu.build_college_or_university(
    name="Massachusetts Institute of Technology",
    address={"city": "Cambridge", "country": "USA"},
    number_of_students=11500,
    departments=["Engineering", "Computer Science", "Physics"],
    founding_date="1861-04-10"
)
```

---

### Medical Types (`medical.py`)

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| MedicalOrganization | `build_medical_organization()` | Medical facilities |
| Hospital | `build_hospital()` | Hospitals |
| Physician | `build_physician()` | Doctors, practices |
| Dentist | `build_dentist()` | Dental practices |
| Pharmacy | `build_pharmacy()` | Pharmacies |
| Drug | `build_drug()` | Medications |
| MedicalCondition | `build_medical_condition()` | Health conditions |
| MedicalProcedure | `build_medical_procedure()` | Medical procedures |
| MedicalTest | `build_medical_test()` | Diagnostic tests |
| MedicalDevice | `build_medical_device()` | Medical equipment |
| MedicalStudy | `build_medical_study()` | Clinical studies |
| MedicalWebPage | `build_medical_web_page()` | Health content pages |

**Example:**
```python
from src_py.jsonld.types import MedicalSchema

medical = MedicalSchema(site_domain, site_name)
schema = medical.build_hospital(
    name="Johns Hopkins Hospital",
    address={"city": "Baltimore", "country": "USA"},
    medical_specialty=["Oncology", "Cardiology", "Neurology"],
    telephone="+1-410-955-5000",
    number_of_beds=1162
)
```

---

### Vehicle Types (`vehicle.py`)

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| Vehicle | `build_vehicle()` | Generic vehicles |
| Car | `build_car()` | Automobiles |
| Motorcycle | `build_motorcycle()` | Motorcycles |
| BusOrCoach | `build_bus_or_coach()` | Buses |
| MotorizedBicycle | `build_motorized_bicycle()` | E-bikes |
| Boat | `build_boat()` | Watercraft |
| RVOrMotorHome | `build_rv_or_motor_home()` | RVs, motorhomes |

**Example:**
```python
from src_py.jsonld.types import VehicleSchema

vehicle = VehicleSchema(site_domain, site_name)
schema = vehicle.build_car(
    name="Tesla Model 3",
    brand="Tesla",
    model="Model 3",
    model_date="2024",
    color="Red",
    fuel_type="Electric",
    mileage_from_odometer=15000,
    price=42990,
    currency="USD"
)
```

---

## Google Rich Results Types (NEW - January 2026)

These schema types align with Google's specific Rich Results features.

### ProfilePage (`profile_page.py`)

ProfilePage helps Google understand the creators that post in an online community.
Valid for: user profiles on forums, author pages, blog "About Me" pages, employee profiles.

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| ProfilePage | `build_profile_page()` | Full profile with interactions |
| ProfilePage | `build_author_profile_page()` | For content creators |
| ProfilePage | `build_team_member_profile()` | For employees |

**Example:**
```python
from src_py.jsonld.types import ProfilePageSchema

profile = ProfilePageSchema(site_domain, site_name)
schema = profile.build_author_profile_page(
    url="/author/john-doe/",
    name="John Doe",
    bio="Senior software developer and tech writer",
    image="/images/authors/john.jpg",
    job_title="Senior Developer",
    social_profiles={
        "twitter": "johndoe",
        "github": "johndoe",
        "linkedin": "in/johndoe"
    },
    expertise=["Python", "JavaScript", "DevOps"]
)
```

---

### Dataset (`dataset.py`)

Dataset schema enables datasets to appear in Google Dataset Search.
Used for: research data, statistical data, machine learning datasets, scientific data.

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| Dataset | `build_dataset()` | Research/statistical data |
| Dataset | `build_dataset_from_item()` | From collection data |
| DataCatalog | `build_data_catalog()` | Catalog of datasets |

**Example:**
```python
from src_py.jsonld.types import DatasetSchema

ds = DatasetSchema(site_domain, site_name)
schema = ds.build_dataset(
    name="Global Temperature Data 2024",
    description="Monthly temperature measurements from weather stations worldwide. Includes over 10,000 stations with historical data from 1950-2024.",
    url="/data/global-temperature-2024/",
    creator={"type": "Organization", "name": "Climate Research Institute"},
    license_url="https://creativecommons.org/licenses/by/4.0/",
    identifier="doi:10.1234/climate2024",
    keywords=["climate", "temperature", "weather", "global warming"],
    date_published="2024-01-15",
    temporal_coverage="1950/2024",
    spatial_coverage="Global",
    distribution=[
        {"url": "/data/climate.csv", "format": "text/csv", "name": "CSV Download"},
        {"url": "/data/climate.json", "format": "application/json", "name": "JSON API"}
    ]
)
```

---

### DiscussionForumPosting (`discussion_forum.py`)

DiscussionForumPosting helps Google identify and feature online discussions in search results.
Used for: forum posts, community discussions, social media posts.

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| DiscussionForumPosting | `build_discussion_forum_posting()` | Forum posts with interactions |
| DiscussionForumPosting | `build_forum_thread()` | Complete thread with replies |
| DiscussionForumPosting | `build_social_media_post()` | Social-style posts |

**Example:**
```python
from src_py.jsonld.types import DiscussionForumSchema

forum = DiscussionForumSchema(site_domain, site_name)
schema = forum.build_forum_thread(
    url="/forum/topic/webpack-configuration/",
    headline="How do I configure webpack for production?",
    author_name="DevUser123",
    date_published="2024-01-10T14:30:00Z",
    text="I'm having trouble setting up webpack for production builds...",
    author_url="/users/devuser123/",
    view_count=1523,
    replies=[
        {
            "text": "You need to set mode: 'production' in your config...",
            "author_name": "WebpackPro",
            "date_published": "2024-01-10T15:00:00Z",
            "like_count": 45
        },
        {
            "text": "Also consider using TerserPlugin for minification...",
            "author_name": "BuildExpert",
            "date_published": "2024-01-10T15:30:00Z",
            "like_count": 32
        }
    ]
)
```

---

### QAPage (`qa_page.py`)

QAPage represents pages containing a single question with user-submitted answers.
Different from FAQPage - QAPage requires user-contributed answers (like StackOverflow).

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| QAPage | `build_qa_page()` | Question with multiple answers |
| QAPage | `build_qa_from_item()` | From collection data |
| QAPage | `build_support_question()` | Single official answer |
| QAPage | `build_community_question()` | StackOverflow style |

**Example:**
```python
from src_py.jsonld.types import QAPageSchema

qa = QAPageSchema(site_domain, site_name)
schema = qa.build_qa_page(
    url="/questions/how-to-center-div/",
    question_text="How do I center a div horizontally and vertically in CSS?",
    question_author="CSSNewbie",
    question_date="2024-01-05",
    question_upvote_count=156,
    answers=[
        {
            "text": "Use flexbox: display: flex; justify-content: center; align-items: center;",
            "author_name": "CSSMaster",
            "date_created": "2024-01-05",
            "upvote_count": 234
        },
        {
            "text": "You can also use CSS Grid: display: grid; place-items: center;",
            "author_name": "GridFan",
            "date_created": "2024-01-05",
            "upvote_count": 89
        }
    ],
    accepted_answer_index=0  # First answer is accepted
)
```

---

### EmployerAggregateRating (`employer_rating.py`)

EmployerAggregateRating displays organization ratings in job search experiences.
Used by: job boards, employer review sites, company profiles.

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| EmployerAggregateRating | `build_employer_aggregate_rating()` | Rating schema |
| EmployerAggregateRating | `build_employer_page()` | Complete profile with reviews |
| EmployerAggregateRating | `build_employer_from_item()` | From collection data |

**Example:**
```python
from src_py.jsonld.types import EmployerRatingSchema

employer = EmployerRatingSchema(site_domain, site_name)
schemas = employer.build_employer_page(
    url="/companies/techcorp/",
    employer_name="TechCorp Inc.",
    rating_value=4.2,
    review_count=1567,
    employer_logo="/images/companies/techcorp-logo.png",
    employer_description="Leading technology company specializing in cloud solutions",
    industry="Technology",
    employee_count="1001-5000",
    founding_date="2005",
    headquarters={"city": "San Francisco", "country": "USA"},
    reviews=[
        {
            "title": "Great work-life balance",
            "text": "Excellent benefits and flexible working hours...",
            "rating": 5,
            "author_name": "Software Engineer",
            "date": "2024-01-10",
            "pros": ["Great benefits", "Remote work options"],
            "cons": ["Fast-paced environment"]
        }
    ]
)
```

---

### VacationRental (`vacation_rental.py`)

VacationRental enables vacation rental listings to display rich information in Google Search.
Used for: property listings, vacation homes, short-term rentals.

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| LodgingBusiness | `build_vacation_rental()` | Full property listing |
| LodgingBusiness | `build_vacation_rental_from_item()` | From collection data |
| ItemList | `build_rental_listing()` | List of rentals |

**Property Types Supported:** Apartment, Cabin, Chalet, Condominium, Cottage, House, Loft, Room, Studio, Suite, Townhouse, Villa

**Example:**
```python
from src_py.jsonld.types import VacationRentalSchema

rental = VacationRentalSchema(site_domain, site_name)
schema = rental.build_vacation_rental(
    url="/rentals/beach-house-malibu/",
    name="Luxury Beach House in Malibu",
    identifier="BH-MALIBU-001",
    latitude=34.02577,
    longitude=-118.78066,
    images=[
        "/images/rentals/bh001-living.jpg",
        "/images/rentals/bh001-bedroom1.jpg",
        "/images/rentals/bh001-bedroom2.jpg",
        "/images/rentals/bh001-kitchen.jpg",
        "/images/rentals/bh001-bathroom.jpg",
        "/images/rentals/bh001-pool.jpg",
        "/images/rentals/bh001-beach.jpg",
        "/images/rentals/bh001-sunset.jpg"
    ],  # Minimum 8 images required
    max_occupancy=8,
    property_type="House",
    description="Stunning oceanfront property with private beach access",
    address={"street": "123 Pacific Coast Hwy", "city": "Malibu", "region": "CA", "country": "USA"},
    num_bedrooms=4,
    num_bathrooms=3.5,
    floor_size={"value": 3200, "unit": "SQF"},
    amenities=["Pool", "Hot Tub", "WiFi", "Ocean View", "Private Beach"],
    checkin_time="15:00",
    checkout_time="11:00",
    rating_value=4.9,
    review_count=127,
    knows_language=["English", "Spanish"]
)
```

---

### Speakable (`speakable.py`)

Speakable identifies sections of articles or webpages suited for audio playback using text-to-speech.
Used by Google Assistant to answer news queries on smart speakers.

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| Article + Speakable | `build_speakable_article()` | Article with TTS sections |
| WebPage + Speakable | `build_speakable_webpage()` | Page with TTS sections |
| NewsArticle + Speakable | `build_speakable_news_article()` | News with TTS |
| SpeakableSpecification | `add_speakable_to_schema()` | Add to existing schema |

**Note:** Currently beta, US English only, requires Google Home and English content.

**Example:**
```python
from src_py.jsonld.types import SpeakableSchema

speakable = SpeakableSchema(site_domain, site_name)
schema = speakable.build_speakable_news_article(
    url="/news/tech-breakthrough-2024/",
    headline="Major AI Breakthrough Announced",
    date_published="2024-01-15T09:00:00Z",
    css_selectors=[
        "[data-speakable='headline']",
        "[data-speakable='summary']",
        ".article-lede"
    ],
    dateline="San Francisco, CA",
    article_section="Technology",
    author_name="Jane Reporter",
    description="Scientists announce groundbreaking advancement in AI research"
)
```

---

### PaywalledContent (`paywalled.py`)

Indicates content that has restricted access behind a subscription or paywall.
Helps Google understand which content is freely accessible vs requiring payment.

| Schema Type | Builder Method | Use Case |
|-------------|----------------|----------|
| Article | `build_paywalled_article()` | Paywalled article |
| NewsArticle | `build_paywalled_news_article()` | Paywalled news |
| Article | `build_subscription_content()` | With pricing info |
| Article | `build_metered_content()` | N free articles model |
| - | `mark_as_paywalled()` | Add to existing schema |

**Example:**
```python
from src_py.jsonld.types import PaywalledContentSchema

paywalled = PaywalledContentSchema(site_domain, site_name)

# Full paywalled article
schema = paywalled.build_paywalled_article(
    url="/premium/market-analysis-2024/",
    headline="Exclusive: 2024 Market Analysis Report",
    date_published="2024-01-15",
    free_section_css_selectors=[".article-preview", ".first-paragraph"],
    description="In-depth analysis of market trends for the coming year",
    author_name="Senior Analyst"
)

# Subscription with pricing
schema = paywalled.build_subscription_content(
    url="/premium/research-report/",
    name="Premium Research Report",
    requires_subscription=True,
    subscription_name="Professional Plan",
    subscription_price=29.99,
    subscription_currency="USD",
    subscription_period="month",
    has_free_trial=True,
    free_trial_days=14
)

# Metered paywall (3 free articles per month)
schema = paywalled.build_metered_content(
    url="/news/article/",
    headline="Latest News",
    date_published="2024-01-15",
    free_articles_per_month=3
)
```

---

## Usage in ASTROFORGE

### 1. Using JsonLdBuilder (Recommended)

The `JsonLdBuilder` class provides a unified API for all schema generation:

```python
from src_py.jsonld import JsonLdBuilder

# Initialize with site config
builder = JsonLdBuilder(site_config)

# Or with strings directly
builder = JsonLdBuilder.from_strings("https://example.com", "Example Site")

# Build schemas
blog_schema = builder.build_for_schema_type(
    schema_type="BlogPosting",
    item=item_data,
    lang_content=lang_content,
    lang_code="en",
    url="/blog/my-post/"
)

# Convert to JSON
json_str = builder.to_json(schema)
```

### 2. Using Individual Schema Classes

For more control, use individual schema classes directly:

```python
from src_py.jsonld.types import (
    PlaceSchema,
    EntertainmentSchema,
    MedicalSchema,
    VehicleSchema
)

# Initialize with site domain and name
place_schema = PlaceSchema("https://example.com", "Example Site")

# Call specific builder methods
attraction = place_schema.build_tourist_attraction(
    name="Grand Canyon",
    description="Natural wonder in Arizona"
)
```

### 3. Collection Schema Types

When creating collection configurations, use the `schema_type` field:

```yaml
# _collection.yaml
collection_type: attractions
schema_type: TouristAttraction

url_config:
  en:
    prefix: attractions
```

### 4. Available Schema Types for Collections

| Schema Type | Best For |
|-------------|----------|
| `BlogPosting` | Blog posts, articles |
| `NewsArticle` | News content |
| `Article` | General articles |
| `Person` | Authors, team members |
| `CreativeWork` | Portfolio items |
| `Product` | E-commerce products |
| `Course` | Online courses |
| `Event` | Events, webinars |
| `JobPosting` | Job listings |
| `SoftwareApplication` | Software/apps |
| `Book` | Books, e-books |
| `Recipe` | Recipes |
| `Service` | Services offered |
| `Organization` | Companies, partners |
| `LocalBusiness` | Local businesses |
| `Restaurant` | Restaurants |
| `Hotel` | Hotels, accommodations |
| `TouristAttraction` | Tourist destinations |
| `Movie` | Films |
| `MusicRecording` | Songs/tracks |
| `VideoGame` | Games |
| `Vehicle` | Vehicles |
| `Car` | Automobiles |
| `Hospital` | Medical facilities |
| `CollegeOrUniversity` | Educational institutions |
| `FAQPage` | FAQ content |
| `HowTo` | Tutorials, guides |
| `Review` | Reviews |

---

## Google Rich Results Support

The following Google Rich Results are fully supported:

| Rich Result Type | Schema Types | Google Docs |
|-----------------|--------------|-------------|
| Article | Article, BlogPosting, NewsArticle | [Article](https://developers.google.com/search/docs/appearance/structured-data/article) |
| Breadcrumb | BreadcrumbList | [Breadcrumb](https://developers.google.com/search/docs/appearance/structured-data/breadcrumb) |
| Book | Book | [Book](https://developers.google.com/search/docs/appearance/structured-data/book) |
| Course | Course | [Course](https://developers.google.com/search/docs/appearance/structured-data/course-info) |
| **Dataset** | Dataset, DataCatalog | [Dataset](https://developers.google.com/search/docs/appearance/structured-data/dataset) |
| **Discussion Forum** | DiscussionForumPosting | [Discussion Forum](https://developers.google.com/search/docs/appearance/structured-data/discussion-forum) |
| **Employer Rating** | EmployerAggregateRating | [Employer Rating](https://developers.google.com/search/docs/appearance/structured-data/employer-aggregate-rating) |
| Event | Event | [Event](https://developers.google.com/search/docs/appearance/structured-data/event) |
| FAQ | FAQPage, Question | [FAQ](https://developers.google.com/search/docs/appearance/structured-data/faqpage) |
| How-To | HowTo | [How-To](https://developers.google.com/search/docs/appearance/structured-data/how-to) |
| Job Posting | JobPosting | [JobPosting](https://developers.google.com/search/docs/appearance/structured-data/job-posting) |
| Local Business | LocalBusiness, Restaurant | [LocalBusiness](https://developers.google.com/search/docs/appearance/structured-data/local-business) |
| Organization | Organization | [Organization](https://developers.google.com/search/docs/appearance/structured-data/organization) |
| Product | Product, Offer | [Product](https://developers.google.com/search/docs/appearance/structured-data/product) |
| **Profile Page** | ProfilePage | [Profile Page](https://developers.google.com/search/docs/appearance/structured-data/profile-page) |
| **Q&A Page** | QAPage, Question, Answer | [Q&A Page](https://developers.google.com/search/docs/appearance/structured-data/qapage) |
| Recipe | Recipe | [Recipe](https://developers.google.com/search/docs/appearance/structured-data/recipe) |
| Software App | SoftwareApplication | [SoftwareApplication](https://developers.google.com/search/docs/appearance/structured-data/software-app) |
| **Speakable** | Article + SpeakableSpecification | [Speakable](https://developers.google.com/search/docs/appearance/structured-data/speakable) |
| **Subscription/Paywalled** | Article + isAccessibleForFree | [Paywalled Content](https://developers.google.com/search/docs/appearance/structured-data/paywalled-content) |
| **Vacation Rental** | LodgingBusiness | [Vacation Rental](https://developers.google.com/search/docs/appearance/structured-data/vacation-rental) |
| Video | VideoObject | [Video](https://developers.google.com/search/docs/appearance/structured-data/video) |

**Bold** = New in January 2026

---

## Validation

All Schema.org markup is validated at three strictness levels:

1. **Level 1 (Relaxed)**: Only validates required properties
2. **Level 2 (Standard)**: Validates required + recommended properties
3. **Level 3 (Strict)**: Full validation including all optional properties

Run validation with:

```bash
just validate <project>
```

---

## Adding New Schema Types

To add a new schema type to the library:

1. **Create or update a module** in `src_py/jsonld/types/`
2. **Inherit from `JsonLdBase`** for common utilities
3. **Add builder method** following the pattern: `build_<type>()`
4. **Update `builder.py`** with import and SCHEMA_TYPE_MAP entry
5. **Update `types/__init__.py`** with export
6. **Update documentation** in `docs/SCHEMA-ORG-COVERAGE.md`

---

*This report reflects the comprehensive Schema.org library in ASTROFORGE as of January 2026.*
