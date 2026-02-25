# ASTROFORGE Component Catalog

> **Single Source of Truth** for all available section components.
>
> **When adding new components**: Update this file FIRST, then implement.

---

## Component Quick Reference

### Navigation & Structure
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Header](#header) | `header` | implemented | Site navigation header |
| [Footer](#footer) | `footer` | implemented | Site footer with links |
| [Breadcrumbs](#breadcrumbs) | `breadcrumbs` | implemented | Navigation trail |
| [Page Header](#page-header) | `page_header` | implemented | Page title section |

### Hero & Introduction
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Hero Section](#hero-section) | `hero` | implemented | Full-width hero |
| [Intro Section](#intro-section) | `intro_section` | implemented | Introduction with media |

### Content Display
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Rich Text Content](#rich-text-content) | `rich_text_content` | implemented | Markdown/HTML block |
| [Feature Grid](#feature-grid) | `feature_grid` | implemented | Features with icons |
| [Stats Counter](#stats-counter) | `stats_counter` | implemented | Animated statistics |
| [Timeline](#timeline) | `timeline` | implemented | Chronological events |
| [Accordion](#accordion) | `accordion` | implemented | Expandable sections |
| [Tabs](#tabs) | `tabs` | implemented | Tabbed content |

### Media
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Image Gallery](#image-gallery) | `image_gallery` | implemented | Photo gallery with lightbox |
| [Video Embed](#video-embed) | `video_embed` | implemented | YouTube/Vimeo/direct |
| [Logo Cloud](#logo-cloud) | `logo_cloud` | implemented | Client logos |

### Products & Services
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Pricing Table](#pricing-table) | `pricing_table` | implemented | Detailed pricing comparison |
| [Pricing Cards](#pricing-cards) | `pricing` | implemented | Simple pricing cards |
| [Service Grid](#service-grid) | `service_grid` | implemented | Services display |
| [Product Showcase](#product-showcase) | `product_showcase` | implemented | Product catalog |
| [Menu Display](#menu-display) | `menu_display` | implemented | Restaurant menu |

### Schema.org Rich Content
| Component | Type Key | Status | Schema Type | Description |
|-----------|----------|--------|-------------|-------------|
| [Course Listing](#course-listing) | `course_listing` | implemented | Course | Educational courses |
| [Event Listing](#event-listing) | `event_listing` | implemented | Event | Events with tickets |
| [Job Listing](#job-listing) | `job_listing` | implemented | JobPosting | Job postings |
| [Book Showcase](#book-showcase) | `book_showcase` | implemented | Book | Books/publications |
| [Recipe Showcase](#recipe-showcase) | `recipe_showcase` | implemented | Recipe | Cooking recipes |
| [Software Showcase](#software-showcase) | `software_showcase` | implemented | SoftwareApplication | Software apps |

### Blog & Portfolio
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Blog Listing](#blog-listing) | `blog_listing` | implemented | Blog posts grid |
| [Blog Category](#blog-category) | `(auto-generated)` | implemented | Category archive page |
| [Tag Archive](#tag-archive) | `(auto-generated)` | implemented | Tag archive page |
| [Author Page](#author-page) | `(auto-generated)` | implemented | Author profile page |
| [Portfolio Grid](#portfolio-grid) | `portfolio_grid` | implemented | Work showcase |

### Scheduling & Hours
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Class Schedule](#class-schedule) | `class_schedule` | implemented | Weekly schedule |
| [Hours Display](#hours-display) | `hours_display` | implemented | Business hours |

### Social Proof
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Testimonial Slider](#testimonial-slider) | `testimonial_slider` | implemented | Customer testimonials |

### Contact & Forms
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Contact Form](#contact-form) | `contact_form` | implemented | Contact form |
| [Contact Details](#contact-details) | `contact_details` | implemented | Contact info display |
| [Map Embed](#map-embed) | `map_embed` | implemented | Location map |
| [Newsletter Signup](#newsletter-signup) | `newsletter_signup` | implemented | Email subscription |

### Call to Action & Lead Generation
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [CTA Banner](#cta-banner) | `call_to_action_banner` | implemented | Call to action banner |
| [Lead Magnet](#lead-magnet) | `lead_magnet` | implemented | Lead capture CTA |

### Related Content & Recommendations
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Related Pages](#related-pages) | `related_pages` | implemented | Related pages across site |
| [Related Content](#related-content) | `related_content` | implemented | Related items from collection |
| [Collection Tags](#collection-tags) | `collection_tags_display` | implemented | Display item tags |

### FAQ & Support
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [FAQ Section](#faq-section) | `faq` | implemented | FAQ with Schema.org |

### People & Team
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Team Showcase](#team-showcase) | `team_showcase` | implemented | Team members |

### Social
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Social Links](#social-links) | `social_links` | implemented | Social media links |

### Enterprise Components (NEW)
| Component | Type Key | Status | Description |
|-----------|----------|--------|-------------|
| [Announcement Banner](#announcement-banner) | `announcement_banner` | implemented | Top notification bar |
| [Feature Showcase](#feature-showcase) | `feature_showcase` | implemented | Alternating image/text |
| [Industry Grid](#industry-grid) | `industry_grid` | implemented | Vertical markets grid |
| [Trust Badges](#trust-badges) | `trust_badges` | implemented | Certifications & awards |

---

## Component Details

---

### Header

**Type**: `header`
**Status**: implemented
**Schema.org**: WPHeader, SiteNavigationElement

Site-wide navigation header with logo, navigation, and mobile menu.

**Variants**: `default` (header styling is handled separately in layout)

```yaml
- type: "header"
  id: "site-header"
  variant: "default"
  content:
    logo_src: "/images/logo.svg"
    logo_alt: "Company Logo"
    logo_text: "Company Name"           # Fallback if no logo_src
    nav_items:
      - label: "Home"
        url: "/"
      - label: "Services"
        url: "/services/"
        children:                       # Dropdown items
          - label: "Web Design"
            url: "/services/web-design/"
          - label: "SEO"
            url: "/services/seo/"
      - label: "Contact"
        url: "/contact/"
        is_cta: true                    # Styled as button
    show_language_switcher: true
    show_search: false
    cta_button:
      text: "Get Started"
      url: "/contact/"
```

---

### Footer

**Type**: `footer`
**Status**: implemented
**Schema.org**: WPFooter

Site-wide footer with link columns, social icons, and newsletter.

**Variants**: `default` (footer styling is handled separately in layout)

```yaml
- type: "footer"
  id: "site-footer"
  variant: "default"
  content:
    logo_src: "/images/logo.svg"
    logo_alt: "Company Logo"
    logo_text: "Company Name"
    tagline: "Your trusted partner"
    link_groups:
      - title: "Company"
        links:
          - text: "About Us"
            url: "/about/"
          - text: "Careers"
            url: "/careers/"
      - title: "Services"
        links:
          - text: "Web Design"
            url: "/services/web-design/"
          - text: "SEO"
            url: "/services/seo/"
    social_links:
      - platform: "facebook"
        url: "https://facebook.com/example"
        label: "Follow on Facebook"
      - platform: "instagram"
        url: "https://instagram.com/example"
      - platform: "linkedin"
        url: "https://linkedin.com/company/example"
    copyright_text: "© 2024 Company Name. All rights reserved."
    bottom_links:
      - text: "Privacy Policy"
        url: "/privacy/"
      - text: "Terms of Service"
        url: "/terms/"
    show_newsletter: true
    newsletter_title: "Subscribe to our newsletter"
    newsletter_placeholder: "Enter your email"
```

**Social Platforms**: `facebook`, `twitter`, `x`, `instagram`, `linkedin`, `youtube`, `tiktok`, `pinterest`, `github`, `dribbble`, `behance`, `medium`, `whatsapp`, `telegram`, `email`, `website`

---

### Breadcrumbs

**Type**: `breadcrumbs`
**Status**: implemented
**Schema.org**: BreadcrumbList

Navigation breadcrumb trail.

**Variants**: `default`, `minimal`, `with-home-icon`

```yaml
- type: "breadcrumbs"
  id: "breadcrumbs"
  variant: "default"
  content:
    items:
      - label: "Home"
        url: "/"
      - label: "Services"
        url: "/services/"
      - label: "Web Design"      # Last item = current page (no url)
```

---

### Page Header

**Type**: `page_header`
**Status**: implemented
**Schema.org**: BreadcrumbList (when breadcrumbs present)

Page title section with optional subtitle.

**Variants**: `default`, `aligned-left`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "page_header"
  id: "page-header"
  variant: "centered"
  content:
    title: "Our Services"
    subtitle: "What we offer"
    breadcrumb_label: "Services"    # For breadcrumb variant
    intro_text: "Optional intro paragraph"
```

---

### Hero Section

**Type**: `hero`
**Status**: implemented
**Schema.org**: WebPageElement

Full-width hero with headline, CTA, and optional media.

**Variants**: `default`, `split`, `minimal`, `enterprise`, `video`, `showcase`, `gradient`, `dark`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

**Basic Example:**
```yaml
- type: "hero"
  id: "hero"
  variant: "default"
  content:
    headline: "Your Main Message"
    subheadline: "Supporting statement that explains the value"
    buttons:
      - type: "primary"
        text: "Get Started"
        url: "/contact/"
      - type: "secondary"
        text: "Learn More"
        url: "/about/"
```

**Enterprise Variant (with stats):**
```yaml
- type: "hero"
  id: "hero"
  variant: "enterprise"
  content:
    headline: "Enterprise Software Solutions"
    subheadline: "Trusted by thousands of companies worldwide"
    badge_text: "New Release"
    buttons:
      - type: "primary"
        text: "Get Started"
        url: "/contact/"
    stats:
      - value: "2.5"
        suffix: "B+"
        label: "Devices Running Platform"
      - value: "500"
        suffix: "K+"
        label: "Active Users"
```

**Video Variant:**
```yaml
- type: "hero"
  id: "hero"
  variant: "video"
  content:
    headline: "See What's Possible"
    subheadline: "Watch our platform in action"
    video_src: "/videos/hero-background.mp4"
    video_poster: "/images/hero-poster.jpg"
    buttons:
      - type: "primary"
        text: "Start Free Trial"
        url: "/signup/"
```

**Showcase Variant (with product mockup):**
```yaml
- type: "hero"
  id: "hero"
  variant: "showcase"
  content:
    headline: "Beautiful Design Tools"
    subheadline: "Create stunning interfaces with ease"
    image_src: "/images/product-screenshot.png"
    image_alt: "Product dashboard screenshot"
    buttons:
      - type: "primary"
        text: "Try for Free"
        url: "/trial/"
```

**Split Variant (two-column):**
```yaml
- type: "hero"
  id: "hero"
  variant: "split"
  content:
    headline: "Work Smarter, Not Harder"
    subheadline: "Automation tools that save you time"
    image_src: "/images/hero-image.jpg"
    image_alt: "Productivity dashboard"
    buttons:
      - type: "primary"
        text: "Learn More"
        url: "/features/"
```

**All Available Props:**
| Prop | Type | Description |
|------|------|-------------|
| `headline` | string | Main headline text (required) |
| `subheadline` | string | Supporting text |
| `buttons` | array | CTA buttons `{type, text, url}` |
| `stats` | array | Stats for enterprise `{value, label, prefix?, suffix?}` |
| `image_src` | string | Image for split/showcase variants |
| `image_alt` | string | Alt text for image |
| `video_src` | string | Video URL for video variant |
| `video_poster` | string | Poster image for video |
| `badge_text` | string | Badge/tag above headline |
| `badge_icon` | string | Icon for badge |
| `background_color` | string | 'dark', 'gradient', or CSS color |
| `layout` | string | Layout override |

---

### Intro Section

**Type**: `intro_section`
**Status**: implemented
**Schema.org**: WebPageElement

Introduction section with text and optional media.

**Variants**: `default`, `split`, `split-reverse`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "intro_section"
  id: "intro"
  variant: "split"
  content:
    title: "About Our Company"
    subtitle: "Our Story"
    text: "Markdown or HTML content describing your company..."
    image_src: "/images/about.jpg"
    image_alt: "Our team at work"
    video_url: "https://youtube.com/watch?v=..."  # Alternative to image
    cta:
      text: "Learn More"
      url: "/about/"
```

---

### Rich Text Content

**Type**: `rich_text_content`
**Status**: implemented
**Schema.org**: WebPageElement

Markdown or HTML content block.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "rich_text_content"
  id: "content"
  variant: "narrow"
  content:
    subheading: "Optional Subheading"
    text: |
      # Heading

      Paragraph text with **bold** and *italic*.

      - List item 1
      - List item 2

      [Link text](https://example.com)
```

---

### Feature Grid

**Type**: `feature_grid`
**Status**: implemented
**Schema.org**: ItemList

Grid of features/benefits with icons.

**Variants**: `default`, `list`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "feature_grid"
  id: "features"
  variant: "grid-3"
  content:
    super_title: "Why Choose Us"
    title: "Our Features"
    features:
      - name: "Fast Delivery"
        description: "We deliver on time, every time."
        icon: "clock"
      - name: "Quality Work"
        description: "Premium quality guaranteed."
        icon: "star"
      - name: "24/7 Support"
        description: "Always here to help."
        icon: "headphones"
```

---

### Stats Counter

**Type**: `stats_counter`
**Status**: implemented

Animated statistics/metrics display.

**Variants**: `default`, `highlight`, `cards`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "stats_counter"
  id: "stats"
  variant: "inline"
  content:
    title: "Our Impact"
    subtitle: "Numbers that speak for themselves"
    stats:
      - value: 500
        label: "Happy Clients"
        suffix: "+"
      - value: 98
        label: "Success Rate"
        suffix: "%"
      - value: 10
        label: "Years Experience"
        prefix: ">"
      - value: "24/7"
        label: "Support"
```

---

### Timeline

**Type**: `timeline`
**Status**: implemented
**Schema.org**: ItemList

Chronological timeline display.

**Variants**: `default`, `alternating`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "timeline"
  id: "history"
  variant: "vertical"
  content:
    title: "Our Journey"
    subtitle: "Key milestones"
    items:
      - title: "Company Founded"
        date: "2015"
        description: "Started with a vision to transform..."
        icon: "<svg>...</svg>"      # Optional custom icon
      - title: "First Major Client"
        date: "2016"
        description: "Signed our first enterprise client."
      - title: "International Expansion"
        date: "2020"
        description: "Opened offices in Europe."
        image_src: "/images/office.jpg"
        image_alt: "European office"
```

---

### Accordion

**Type**: `accordion`
**Status**: implemented

Expandable/collapsible content sections.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "accordion"
  id: "faq-accordion"
  variant: "default"
  content:
    title: "Frequently Asked Questions"
    subtitle: "Find answers to common questions"
    allow_multiple: false           # Allow multiple open at once
    items:
      - title: "What services do you offer?"
        content: "We offer web design, development, and SEO services."
        is_open: true               # Initially expanded
      - title: "How much does it cost?"
        content: "Pricing varies based on project scope. Contact us for a quote."
      - title: "What is your turnaround time?"
        content: "Most projects are completed within 4-8 weeks."
```

---

### Tabs

**Type**: `tabs`
**Status**: implemented

Tabbed content organization.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "tabs"
  id: "service-tabs"
  variant: "default"
  content:
    title: "Our Services"
    items:
      - label: "Web Design"
        icon: "<svg>...</svg>"      # Optional
        content: |
          ## Web Design

          We create beautiful, responsive websites...
      - label: "Development"
        content: |
          ## Development

          Full-stack development services...
      - label: "SEO"
        content: |
          ## SEO

          Search engine optimization...
```

---

### Image Gallery

**Type**: `image_gallery`
**Status**: implemented
**Schema.org**: ImageGallery

Photo gallery with multiple layouts and lightbox.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "image_gallery"
  id: "gallery"
  variant: "grid"
  content:
    title: "Our Work"
    subtitle: "Browse our portfolio"
    images:
      - src: "/images/project1.jpg"
        alt: "Project 1"
        caption: "E-commerce redesign"
        thumbnail_src: "/images/project1-thumb.jpg"  # Optional
      - src: "/images/project2.jpg"
        alt: "Project 2"
        caption: "Brand identity"
      - src: "/images/project3.jpg"
        alt: "Project 3"
```

---

### Video Embed

**Type**: `video_embed`
**Status**: implemented
**Schema.org**: VideoObject

Embed YouTube, Vimeo, or direct video.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "video_embed"
  id: "video"
  variant: "default"
  content:
    title: "Watch Our Story"
    video_url: "https://youtube.com/watch?v=dQw4w9WgXcQ"
    poster_src: "/images/video-poster.jpg"    # Thumbnail for direct video
    poster_alt: "Video thumbnail"
    caption: "Our company story"
    autoplay: false
    muted: true
```

**Supported Platforms**: YouTube, Vimeo, direct video files (mp4, webm)

---

### Logo Cloud

**Type**: `logo_cloud`
**Status**: implemented
**Schema.org**: Organization[] (when named)

Client/partner logo showcase.

**Variants**: `default`, `scroll`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "logo_cloud"
  id: "clients"
  variant: "grid"
  content:
    title: "Trusted By"
    subtitle: "Companies we've worked with"
    logos:
      - name: "Acme Corp"
        src: "/images/logos/acme.svg"
        alt: "Acme Corporation"
        url: "https://acme.com"       # Optional link
      - name: "TechStart"
        src: "/images/logos/techstart.svg"
        alt: "TechStart Inc"
      - name: "Global Systems"
        src: "/images/logos/global.svg"
```

---

### Pricing Table

**Type**: `pricing_table`
**Status**: implemented
**Schema.org**: ItemList of Offer

Pricing tiers comparison.

**Variants**: `default`, `comparison`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "pricing_table"
  id: "pricing"
  variant: "featured"
  content:
    title: "Choose Your Plan"
    subtitle: "Start free, upgrade when you need"
    billing_toggle:
      monthly_label: "Monthly"
      yearly_label: "Yearly"
      yearly_discount: "Save 20%"
    tiers:
      - name: "Starter"
        slug: "starter"
        description: "Perfect for small businesses"
        price_monthly: 29
        price_yearly: 290
        currency: "USD"
        features:
          - text: "5 projects"
            included: true
          - text: "Basic analytics"
            included: true
          - text: "Priority support"
            included: false
        cta_text: "Get Started"
        cta_url: "/signup?plan=starter"
      - name: "Professional"
        slug: "professional"
        description: "For growing businesses"
        price_monthly: 99
        price_yearly: 990
        currency: "USD"
        is_featured: true
        badge: "Most Popular"
        features:
          - text: "Unlimited projects"
            included: true
          - text: "Advanced analytics"
            included: true
          - text: "Priority support"
            included: true
        cta_text: "Start Free Trial"
        cta_url: "/signup?plan=professional"
      - name: "Enterprise"
        slug: "enterprise"
        description: "Full-service solution"
        price_display: "Custom"       # For custom pricing
        currency: "USD"
        features:
          - text: "Everything in Pro"
            included: true
          - text: "Dedicated account manager"
            included: true
          - text: "Custom integrations"
            included: true
        cta_text: "Contact Sales"
        cta_url: "/contact?plan=enterprise"
```

---

### Service Grid

**Type**: `service_grid`
**Status**: implemented
**Schema.org**: ItemList of Service

Services/offerings display.

**Variants**: `default`, `list`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "service_grid"
  id: "services"
  variant: "cards"
  content:
    title: "Our Services"
    subtitle: "What we do best"
    services:
      - name: "Web Design"
        slug: "web-design"
        description: "Beautiful, responsive websites that convert."
        icon: "palette"
        image_src: "/images/services/web-design.jpg"
        image_alt: "Web design service"
        price:
          amount: 999
          currency: "USD"
          unit: "starting at"
        features:
          - "Custom design"
          - "Mobile responsive"
          - "SEO optimized"
        cta_text: "Learn More"
        cta_url: "/services/web-design/"
      - name: "SEO"
        slug: "seo"
        description: "Rank higher, get more traffic."
        icon: "trending-up"
        cta_text: "Learn More"
        cta_url: "/services/seo/"
```

---

### Menu Display

**Type**: `menu_display`
**Status**: implemented
**Schema.org**: Menu with MenuItem

Restaurant menu with categories and dietary tags.

**Variants**: `default`, `grid`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "menu_display"
  id: "menu"
  variant: "categories"
  content:
    title: "Our Menu"
    subtitle: "Fresh ingredients, authentic recipes"
    currency: "EUR"
    pdf_url: "/menu.pdf"            # Optional PDF link
    categories:
      - name: "Appetizers"
        slug: "appetizers"
        description: "Start your meal right"
        items:
          - name: "Bruschetta"
            slug: "bruschetta"
            description: "Toasted bread with tomatoes and basil"
            price: 8.50
            dietary: ["vegetarian"]
            is_featured: false
          - name: "Calamari"
            slug: "calamari"
            description: "Crispy fried squid with aioli"
            price: 12.00
            is_featured: true
      - name: "Main Courses"
        slug: "mains"
        items:
          - name: "Grilled Salmon"
            description: "Fresh Atlantic salmon with vegetables"
            price: 24.00
          - name: "Pasta Carbonara"
            description: "Classic Roman recipe"
            price: 16.00
            dietary: ["vegetarian"]
```

**Dietary Tags**: `vegetarian`, `vegan`, `gluten-free`, `spicy`, `halal`, `kosher`

---

### Blog Listing

**Type**: `blog_listing`
**Status**: implemented
**Schema.org**: Blog + BlogPosting

Blog posts grid with filtering. When posts have a `category_id`, the category name is automatically displayed as a clickable link to the category page.

**Variants**: `default`, `list`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "blog_listing"
  id: "blog"
  variant: "grid"
  content:
    title: "Latest Articles"
    subtitle: "Insights and updates"
    show_pagination: true
    posts_per_page: 9
    posts:
      - title: "10 SEO Tips for 2024"
        slug: "seo-tips-2024"
        excerpt: "Discover the latest SEO strategies..."
        featured_image_src: "/images/blog/seo-tips.jpg"
        featured_image_alt: "SEO tips infographic"
        author:
          name: "John Smith"
          slug: "john-smith"
          image: "/images/team/john.jpg"
        date_published: "2024-01-15"
        categories:
          - "SEO"
          - "Marketing"
        tags:
          - "seo"
          - "tips"
        reading_time: 8
      - title: "Web Design Trends"
        slug: "web-design-trends"
        excerpt: "What's hot in web design..."
        author:
          name: "Jane Doe"
          slug: "jane-doe"
        date_published: "2024-01-10"
        categories:
          - "Design"
        reading_time: 5
```

---

### Blog Category

**Type**: `(auto-generated)`
**Status**: implemented
**Schema.org**: CollectionPage, ItemList of BlogPosting

Category archive page showing all posts in a category. Auto-generated from `_collection.yaml` category definitions.

**Generated URLs**:
- `/en/blog/training/` (English)
- `/hr/blog/trening/` (Croatian - translated slug)

**Features**:
- Category header with name and description
- Post count per language
- Grid of posts in the category
- Breadcrumbs with BreadcrumbList schema
- Full structured data

**Automatic Category Linking**:
When blog posts have a `category_id`, the category name is automatically displayed as a clickable link to the category page across all views:
- Blog listing pages
- Author pages
- Tag archive pages

This linking is handled automatically by the generator - no additional configuration needed.

**Configuration**: See `_collection.yaml` categories array in the [Collections & Blog](/docs/ai-guide/README.md#collections--blog) section.

---

### Tag Archive

**Type**: `(auto-generated)`
**Status**: implemented
**Schema.org**: CollectionPage, ItemList

Tag archive page showing all posts with a specific tag. Auto-generated from post tags.

**Generated URLs**:
- `/en/tags/fitness/` (English)
- `/hr/oznake/fitness/` (Croatian - translated prefix)

**Features**:
- Tag header with post count
- Grid of posts with the tag
- Breadcrumbs with BreadcrumbList schema
- Back link to tags index

**Configuration**: Tags are defined per-language in each blog post's `tags` array.

---

### Author Page

**Type**: `(auto-generated)`
**Status**: implemented
**Schema.org**: ProfilePage, Person

Author profile page with bio and list of their posts. Auto-generated from `_collection.yaml` authors array.

**Generated URLs**:
- `/en/author/john-smith/` (English)
- `/hr/autor/john-smith/` (Croatian - translated prefix)

**Features**:
- Author image and bio
- Social links (Instagram, YouTube, Twitter, LinkedIn, Website)
- Credentials list (certifications, qualifications)
- Grid of author's posts
- Breadcrumbs with BreadcrumbList schema
- Person structured data

**Configuration**: See `_collection.yaml` authors array in the [Collections & Blog](/docs/ai-guide/README.md#collections--blog) section.

---

### Portfolio Grid

**Type**: `portfolio_grid`
**Status**: implemented
**Schema.org**: ItemList of CreativeWork

Portfolio/work showcase with filtering.

**Variants**: `default`, `masonry`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "portfolio_grid"
  id: "portfolio"
  variant: "filterable"
  content:
    title: "Our Work"
    subtitle: "Selected projects"
    show_filter: true
    categories:
      - "Web Design"
      - "Branding"
      - "E-commerce"
    projects:
      - title: "TechStart Platform"
        slug: "techstart"
        description: "Complete redesign of SaaS dashboard"
        category: "Web Design"
        thumbnail_src: "/images/portfolio/techstart.jpg"
        thumbnail_alt: "TechStart platform screenshot"
        client: "TechStart Inc."
        date: "2024-03"
        url: "/portfolio/techstart/"
      - title: "GreenGrocer Shop"
        slug: "greengrocer"
        description: "E-commerce platform for organic produce"
        category: "E-commerce"
        thumbnail_src: "/images/portfolio/greengrocer.jpg"
        thumbnail_alt: "GreenGrocer website"
        client: "GreenGrocer Ltd."
        date: "2024-02"
```

---

### Class Schedule

**Type**: `class_schedule`
**Status**: implemented
**Schema.org**: Event

Weekly class schedule for fitness, yoga, education.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "class_schedule"
  id: "schedule"
  variant: "weekly"
  content:
    title: "Class Schedule"
    subtitle: "Find your perfect class"
    day_labels:
      - "Sunday"
      - "Monday"
      - "Tuesday"
      - "Wednesday"
      - "Thursday"
      - "Friday"
      - "Saturday"
    classes:
      - name: "Morning Vinyasa"
        slug: "morning-vinyasa"
        description: "Start your day with energizing flow"
        instructor:
          name: "Sarah Johnson"
          slug: "sarah-johnson"
          image: "/images/instructors/sarah.jpg"
        day_of_week: 1              # 0=Sunday, 1=Monday, ..., 6=Saturday
        start_time: "07:00"
        duration_minutes: 60
        location: "Main Studio"
        level: "All Levels"
        capacity: 20
        spots_available: 8
        booking_url: "/book?class=morning-vinyasa"
      - name: "Power Yoga"
        slug: "power-yoga"
        instructor:
          name: "Mike Chen"
          slug: "mike-chen"
        day_of_week: 2
        start_time: "18:30"
        duration_minutes: 75
        level: "Intermediate"
```

---

### Hours Display

**Type**: `hours_display`
**Status**: implemented
**Schema.org**: OpeningHoursSpecification

Business hours display with open/closed status.

**Variants**: `default`, `detailed`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "hours_display"
  id: "hours"
  variant: "with-status"
  content:
    title: "Opening Hours"
    subtitle: "Visit us"
    show_current_status: true       # Show "Open Now" / "Closed"
    hours:
      - days: "Monday - Friday"
        hours: "9:00 - 18:00"
      - days: "Saturday"
        hours: "10:00 - 16:00"
      - days: "Sunday"
        hours: "Closed"
        is_closed: true
    note: "Holiday hours may vary"
```

---

### Testimonial Slider

**Type**: `testimonial_slider`
**Status**: implemented
**Schema.org**: Review

Customer testimonials.

**Variants**: `default`, `bubble`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "testimonial_slider"
  id: "testimonials"
  variant: "slider"
  content:
    title: "What Our Clients Say"
    testimonials:
      - quote: "They transformed our online presence completely."
        author_name: "John Smith"
        author_title: "CEO, TechStart"
      - quote: "Professional, responsive, and delivered on time."
        author_name: "Jane Doe"
        author_title: "Marketing Director, Acme Corp"
```

---

### Contact Form

**Type**: `contact_form`
**Status**: implemented
**Schema.org**: ContactPoint

Contact form with validation.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "contact_form"
  id: "contact-form"
  variant: "default"
  content:
    form_title: "Send Us a Message"
    submit_button_text: "Send Message"
    success_message: "Thank you! We'll be in touch soon."
    error_message: "Something went wrong. Please try again."
```

---

### Contact Details

**Type**: `contact_details`
**Status**: implemented
**Schema.org**: LocalBusiness/Organization

Display contact information.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "contact_details"
  id: "contact-info"
  variant: "card"
  content:
    title: "Get in Touch"
    email: "hello@example.com"
    phone: "+1-555-123-4567"
    address: "123 Main Street, City, Country"
```

---

### Map Embed

**Type**: `map_embed`
**Status**: implemented
**Schema.org**: Place with geo

Embedded location map.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "map_embed"
  id: "map"
  variant: "default"
  content:
    map_description: "Find us at our office"
```

---

### Newsletter Signup

**Type**: `newsletter_signup`
**Status**: implemented

Email newsletter subscription form.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "newsletter_signup"
  id: "newsletter"
  variant: "full"
  content:
    title: "Stay Updated"
    subtitle: "Get the latest news and updates"
    placeholder: "Enter your email address"
    button_text: "Subscribe"
    form_action: "https://..."      # Newsletter service endpoint
    privacy_text: "We respect your privacy. <a href='/privacy/'>Read our policy</a>."
    success_message: "Thanks for subscribing!"
```

---

### CTA Banner

**Type**: `call_to_action_banner`
**Status**: implemented
**Schema.org**: WebPageElement

Call-to-action banner section.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "call_to_action_banner"
  id: "cta"
  variant: "highlight"
  content:
    title: "Ready to Get Started?"
    button:
      type: "primary"
      text: "Contact Us"
      url: "/contact/"
```

---

### FAQ Section

**Type**: `faq`
**Status**: implemented
**Schema.org**: FAQPage

Frequently asked questions with Schema.org markup.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "faq"
  id: "faq"
  variant: "accordion"
  content:
    title: "Frequently Asked Questions"
    questions:
      - question: "What services do you offer?"
        answer: "We offer web design, development, SEO, and digital marketing services."
      - question: "How much does it cost?"
        answer: "Pricing varies based on project requirements. Contact us for a custom quote."
      - question: "What is your turnaround time?"
        answer: "Most projects are completed within 4-8 weeks depending on complexity."
```

---

### Team Showcase

**Type**: `team_showcase`
**Status**: implemented
**Schema.org**: ItemList of Person

Display team members.

**Variants**: `default` only

> **Note**: No variant CSS exists. See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)

```yaml
- type: "team_showcase"
  id: "team"
  variant: "grid"
  content:
    title: "Meet Our Team"
    team_members:
      - name: "John Smith"
        role: "CEO & Founder"
        bio: "20+ years of industry experience..."
      - name: "Jane Doe"
        role: "Lead Designer"
        bio: "Award-winning designer..."
```

---

### Social Links

**Type**: `social_links`
**Status**: implemented

Social media profile links section.

**Variants**: `default`, `buttons`, `icons-only`

> **Note**: See [COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md) for CSS variant details

```yaml
- type: "social_links"
  id: "social"
  variant: "icons"
  content:
    title: "Follow Us"
    links:
      - platform: "facebook"
        url: "https://facebook.com/example"
        label: "Follow on Facebook"
      - platform: "instagram"
        url: "https://instagram.com/example"
      - platform: "twitter"
        url: "https://twitter.com/example"
      - platform: "linkedin"
        url: "https://linkedin.com/company/example"
      - platform: "youtube"
        url: "https://youtube.com/@example"
```

**Available Platforms**: `facebook`, `twitter`, `x`, `instagram`, `linkedin`, `youtube`, `tiktok`, `pinterest`, `github`, `dribbble`, `behance`, `medium`, `whatsapp`, `telegram`, `email`, `website`

---

### Announcement Banner

**Type**: `announcement_banner`
**Status**: implemented

Top-of-page notification banner for announcements, promotions, or news. Enterprise-grade notification component.

**Variants**: `default`, `highlight`, `subtle`

```yaml
- type: "announcement_banner"
  id: "announcement"
  variant: "default"
  content:
    text: "New partnership announced with NVIDIA!"
    link_text: "Learn more"
    link_url: "/news/nvidia-partnership/"
    dismissible: true
    background_color: "#0f172a"      # Optional custom color
    text_color: "#ffffff"            # Optional custom color
```

---

### Feature Showcase

**Type**: `feature_showcase`
**Status**: implemented
**Schema.org**: ItemList

Enterprise-grade feature presentation with alternating 50/50 image/text layouts.

**Variants**: `default`, `cards`, `minimal`

```yaml
- type: "feature_showcase"
  id: "features"
  variant: "default"
  content:
    title: "Why Choose Our Platform"
    subtitle: "Enterprise-grade features for modern businesses"
    alternate_layout: true
    features:
      - title: "Design Excellence"
        description: "Create beautiful user interfaces with our design system."
        image_src: "/images/feature-design.jpg"
        image_alt: "Design interface screenshot"
        cta:
          text: "Learn More"
          url: "/features/design/"
          type: "primary"
      - title: "Quality Assurance"
        description: "Automated testing and quality checks built-in."
        image_src: "/images/feature-qa.jpg"
        image_alt: "Quality dashboard"
        cta:
          text: "Explore"
          url: "/features/quality/"
      - title: "Development Speed"
        description: "Ship faster with our integrated tools."
        image_src: "/images/feature-dev.jpg"
        image_alt: "Development workflow"
```

---

### Industry Grid

**Type**: `industry_grid`
**Status**: implemented
**Schema.org**: ItemList

Showcase vertical markets/industries in a responsive grid. Enterprise component for demonstrating market coverage.

**Variants**: `default`, `cards`, `icons`

```yaml
- type: "industry_grid"
  id: "industries"
  variant: "default"
  content:
    title: "Industries We Serve"
    subtitle: "Trusted across diverse markets"
    columns: 4
    industries:
      - name: "Healthcare"
        description: "HIPAA-compliant solutions"
        image_src: "/images/industries/healthcare.jpg"
        url: "/industries/healthcare/"
      - name: "Finance"
        description: "Secure financial applications"
        image_src: "/images/industries/finance.jpg"
        url: "/industries/finance/"
      - name: "Manufacturing"
        description: "Industry 4.0 solutions"
        icon: "<svg>...</svg>"
        url: "/industries/manufacturing/"
      - name: "Automotive"
        description: "Connected vehicle systems"
        image_src: "/images/industries/automotive.jpg"
        url: "/industries/automotive/"
```

---

### Trust Badges

**Type**: `trust_badges`
**Status**: implemented

Display certifications, awards, and trust signals for enterprise credibility.

**Variants**: `default`, `compact`, `detailed`

```yaml
- type: "trust_badges"
  id: "trust"
  variant: "default"
  content:
    title: "Trusted & Certified"
    subtitle: "Industry-recognized compliance"
    badges:
      - name: "ISO 27001"
        image_src: "/images/badges/iso27001.svg"
        url: "https://example.com/certifications"
        description: "Information Security"
      - name: "SOC 2 Type II"
        image_src: "/images/badges/soc2.svg"
        description: "Security & Availability"
      - name: "GDPR Compliant"
        image_src: "/images/badges/gdpr.svg"
```

---

## Enterprise Hero Variants

The hero section supports multiple enterprise variants for professional landing pages:

**Available Variants:**

| Variant | Description | Best For |
|---------|-------------|----------|
| `default` | Centered layout with light gradient | General landing pages |
| `split` | Two-column with image on right | Product showcases |
| `minimal` | Reduced padding, smaller text | Interior pages |
| `enterprise` | Stats bar below content | Corporate/B2B pages |
| `video` | Full-width background video | Brand storytelling |
| `showcase` | Floating product mockup | SaaS/App landing pages |
| `gradient` | Gradient text effect | Modern/creative brands |
| `dark` | Dark theme with light text | Tech/developer audiences |

**Enterprise Example with Stats:**
```yaml
- type: "hero"
  id: "hero"
  variant: "enterprise"
  content:
    headline: "Your Software Excellence Begins Here"
    subheadline: "Build, deploy, and scale with confidence. Trusted by billions of devices worldwide."
    badge_text: "Now Available"
    buttons:
      - type: "primary"
        text: "Get Started"
        url: "/contact/"
      - type: "secondary"
        text: "View Products"
        url: "/products/"
    stats:
      - value: "2.5"
        suffix: "B+"
        label: "Devices"
      - value: "500"
        suffix: "K+"
        label: "Developers"
      - value: "25"
        suffix: "+"
        label: "Years"
```

**Dark Variant Example:**
```yaml
- type: "hero"
  id: "hero"
  variant: "dark"
  content:
    headline: "Built for Developers"
    subheadline: "The tools you need to ship faster"
    badge_text: "Developer Preview"
    buttons:
      - type: "primary"
        text: "Start Building"
        url: "/developers/"
```

---

## Status Legend

| Status | Meaning |
|--------|---------|
| `implemented` | Ready for production use |
| `partial` | Exists but needs enhancement |
| `planned` | Not yet implemented |

---

## Adding New Components

When implementing a new component:

1. Add entry to this catalog with `planned` status
2. Create Pydantic model in appropriate file under `src_py/config_models/sections/`:
   - `core.py` - Hero, features, testimonials, contact
   - `commerce.py` - Pricing, products, services
   - `content.py` - Blog, portfolio, gallery, video
   - `navigation.py` - Breadcrumbs, header, footer
   - `venue.py` - Menu, schedule, hours
   - `schema_rich.py` - Course, book, event, recipe, job, software
   - `engagement.py` - Stats, intro, newsletter, lead magnet
   - `recommendations.py` - Related content, tags
3. Export the model from `src_py/config_models/sections/__init__.py`
4. Add to `TYPE_TO_CONTENT_MODEL_MAP` in `src_py/config_models/sections/section.py`
5. Create Astro template in `templates_astro/src/components/sections/`
6. Add Schema.org generation in `data_preparer.py` (if applicable)
7. Update this catalog to `implemented` status
8. Add YAML example in `sample-configs/`

---

*Last updated: 2026-01-21*

---

## Related Documentation

- **[COMPONENT-VARIANTS.md](./COMPONENT-VARIANTS.md)** - Quick reference for CSS variants
- **[Developer Guide](../developer-guide/README.md)** - Framework development conventions
- **[Syntax Rules](./SYNTAX-RULES.md)** - YAML config syntax rules
