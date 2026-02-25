# Component Registry

Central registry of all section components, their variants, props, and Schema.org mappings.

> **Philosophy**: One component serves ALL website types. A `pricing-table` for a SaaS company is the same component as for a yoga studio - differentiated only by variant styling and YAML content.

> **When adding a new component**: Add entry here FIRST, then implement.

---

## Universal Design Principles

1. **Headless UI**: Components are styling-agnostic shells. All visual styling in `master.css` via `data-variant` attributes.

2. **Structured Data Built-in**: Every component that represents entities (people, products, events, etc.) generates Schema.org JSON-LD.

3. **Multilingual Native**: Zero hardcoded strings. All text comes from YAML config per language.

4. **Variant-Based Differentiation**: Same component serves different industries through variants (e.g., `pricing-table` with `saas`, `wellness`, `restaurant` variants).

---

## Component Status Legend

| Status | Meaning |
|--------|---------|
| `implemented` | Ready for production use |
| `partial` | Exists but needs enhancement |
| `planned-p0` | Critical priority, implement next |
| `planned-p1` | High priority |
| `planned-p2` | Medium priority |
| `planned-p3` | Low priority |
| `deprecated` | Being phased out |

---

## Navigation & Structure

### `breadcrumbs`

**Purpose**: Navigation breadcrumb trail with Schema.org BreadcrumbList

**Variants**:
- `default` - Standard breadcrumb with separators
- `minimal` - Text-only, no visual separators
- `with-home-icon` - Home icon instead of text

**Schema.org**: `BreadcrumbList`

**Props**:
```typescript
interface Props {
  variant?: 'default' | 'minimal' | 'with-home-icon';
  content: {
    items: Array<{
      label: string;
      url: string;
    }>;
  };
}
```

**YAML Example**:
```yaml
- type: "breadcrumbs"
  variant: "default"
  content:
    items:
      - label: "Home"
        url: "/"
      - label: "Services"
        url: "/services"
      - label: "Web Development"
        url: "/services/web-development"
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/breadcrumbs.astro.j2`
- Model: `src_py/config_models/sections.py` → `BreadcrumbsSectionContentModel`

---

### `page-header`

**Purpose**: Page title with optional breadcrumbs and subtitle

**Variants** (CSS-supported):
- `default` - Simple centered header
- `aligned-left` - Left-aligned with description

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `BreadcrumbList` (when breadcrumbs present)

**Props**:
```typescript
interface Props {
  variant?: 'default' | 'with-breadcrumbs' | 'hero-style' | 'left-aligned';
  content: {
    title: string;
    subtitle?: string;
    breadcrumbs?: Array<{
      label: string;
      url: string;
    }>;
  };
}
```

**Files**:
- Component: `templates_astro/src/components/sections/page-header.astro`
- Model: `src_py/config_models/sections.py` → `PageHeaderContent`

**Status**: implemented

---

### `header` (Site Header/Navbar)

**Purpose**: Site-wide navigation header

**Variants**:
- `default` - Standard header with logo and nav
- `transparent` - Transparent background (for hero overlays)
- `sticky` - Sticks to top on scroll
- `centered` - Centered logo with nav below

**Schema.org**: `WPHeader`

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/header.astro.j2`
- Model: `src_py/config_models/sections.py` → `HeaderSectionContentModel`

---

### `footer`

**Purpose**: Site-wide footer with links, contact, social

**Variants**:
- `default` - Multi-column with all info
- `minimal` - Single row, essential links only
- `mega` - Large footer with many sections
- `centered` - Centered layout

**Schema.org**: `WPFooter`

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/footer.astro.j2`
- Model: `src_py/config_models/sections.py` → `FooterSectionContentModel`

---

## Hero & Introduction

### `hero-section`

**Purpose**: Full-width hero with headline, CTA, and optional media

**Variants** (CSS-supported):
- `default` - Text centered
- `split` - Text left, image right
- `minimal` - Simple text-only hero

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `WebPageElement`

**Props**:
```typescript
interface Props {
  variant?: 'centered' | 'split' | 'split-reverse' | 'video-bg' | 'slider' | 'fullscreen' | 'minimal';
  content: {
    headline: string;
    subheadline?: string;
    cta_primary?: { text: string; url: string };
    cta_secondary?: { text: string; url: string };
    image?: { src: string; alt: string };
    video_url?: string;
    slides?: Array<{
      headline: string;
      subheadline?: string;
      image?: { src: string; alt: string };
    }>;
  };
}
```

**Files**:
- Component: `templates_astro/src/components/sections/hero-section.astro`
- Model: `src_py/config_models/sections.py` → `HeroContent`

**Status**: implemented (needs variant expansion)

---

### `intro-section`

**Purpose**: Introduction/about section with optional media

**Variants** (CSS-supported):
- `default` - Text with optional image
- `split` - 50/50 text and media
- `split-reverse` - Media left, text right

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `WebPageElement`

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/intro-section.astro.j2`
- Model: `src_py/config_models/sections.py` → `IntroSectionContentModel`

---

### `announcement-bar`

**Purpose**: Top-of-page announcement banner

**Variants**:
- `default` - Simple message with optional link
- `dismissible` - User can close it
- `countdown` - With countdown timer (for sales, events)

**Status**: planned-p2

---

## Content Display

### `rich-text-content`

**Purpose**: Markdown/HTML content block

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `WebPageElement` with `text`

**Files**:
- Component: `templates_astro/src/components/sections/rich-text-content.astro`
- Model: `src_py/config_models/sections.py` → `RichTextContent`

**Status**: implemented

---

### `feature-grid`

**Purpose**: Grid of features/benefits with icons

**Variants** (CSS-supported):
- `default` - Grid layout
- `list` - Vertical list

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `ItemList`

**Props**:
```typescript
interface Props {
  variant?: 'grid-2' | 'grid-3' | 'grid-4' | 'list' | 'alternating';
  content: {
    title?: string;
    subtitle?: string;
    features: Array<{
      title: string;
      description: string;
      icon?: string;
      image?: { src: string; alt: string };
      link?: { text: string; url: string };
    }>;
  };
}
```

**Files**:
- Component: `templates_astro/src/components/sections/feature-grid.astro`
- Model: `src_py/config_models/sections.py` → `FeatureGridContent`

**Status**: implemented

---

### `stats-counter`

**Purpose**: Animated statistics/metrics display

**Variants** (CSS-supported):
- `default` - Standard stats display
- `highlight` - Large highlighted numbers
- `cards` - Card-based layout

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Props**:
```typescript
interface Props {
  variant?: 'inline' | 'grid' | 'large' | 'animated';
  content: {
    title?: string;
    stats: Array<{
      value: number | string;
      label: string;
      prefix?: string;  // e.g., "$"
      suffix?: string;  // e.g., "+", "%"
    }>;
  };
}
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/stats-counter.astro.j2`
- Model: `src_py/config_models/sections.py` → `StatsCounterSectionContentModel`

---

### `timeline`

**Purpose**: Chronological timeline display

**Variants** (CSS-supported):
- `default` - Vertical timeline
- `alternating` - Alternating left/right

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `ItemList`

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/timeline.astro.j2`
- Model: `src_py/config_models/sections.py` → `TimelineSectionContentModel`

---

### `accordion`

**Purpose**: Expandable/collapsible content sections

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/accordion.astro.j2`
- Model: `src_py/config_models/sections.py` → `AccordionSectionContentModel`

---

### `tabs`

**Purpose**: Tabbed content organization

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/tabs.astro.j2`
- Model: `src_py/config_models/sections.py` → `TabsSectionContentModel`

---

### `cards-grid`

**Purpose**: Generic card grid for any content type

**Variants**:
- `grid-2` - 2 columns
- `grid-3` - 3 columns
- `grid-4` - 4 columns
- `masonry` - Masonry layout

**Schema.org**: `ItemList`

**Status**: planned-p1

---

### `comparison-table`

**Purpose**: Feature/product comparison table

**Variants**:
- `default` - Standard comparison table
- `highlight-recommended` - Highlight recommended option

**Schema.org**: `ItemList`

**Status**: planned-p1

---

### `process-steps`

**Purpose**: How it works / process visualization

**Variants**:
- `numbered` - Numbered steps
- `icons` - Icon-based steps
- `timeline` - Timeline visualization
- `cards` - Step cards

**Schema.org**: `HowTo` with `HowToStep[]`

**Status**: planned-p1

---

## Media

### `image-gallery`

**Purpose**: Image gallery with multiple layouts

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `ImageGallery`

**Props**:
```typescript
interface Props {
  variant?: 'grid' | 'masonry' | 'slider' | 'lightbox';
  content: {
    title?: string;
    images: Array<{
      src: string;
      alt: string;
      caption?: string;
    }>;
  };
}
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/image-gallery.astro.j2`
- Model: `src_py/config_models/sections.py` → `ImageGallerySectionContentModel`

---

### `video-embed`

**Purpose**: Single video embed

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `VideoObject`

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/video-embed.astro.j2`
- Model: `src_py/config_models/sections.py` → `VideoEmbedSectionContentModel`

---

### `logo-cloud`

**Purpose**: Client/partner logo showcase

**Variants** (CSS-supported):
- `default` - Static grid
- `scroll` - Infinite scroll animation

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `Organization[]` (when named)

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/logo-cloud.astro.j2`
- Model: `src_py/config_models/sections.py` → `LogoCloudSectionContentModel`

---

### `before-after`

**Purpose**: Before/after comparison slider

**Variants**:
- `slider` - Drag slider comparison
- `side-by-side` - Static side-by-side

**Status**: planned-p2

---

## Social Proof & Trust

### `testimonial-slider`

**Purpose**: Customer testimonials

**Variants** (CSS-supported):
- `default` - Standard testimonial slider
- `bubble` - Speech bubble style

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `Review[]`

**Props**:
```typescript
interface Props {
  variant?: 'slider' | 'grid' | 'single' | 'cards' | 'video';
  content: {
    title?: string;
    testimonials: Array<{
      quote: string;
      author: string;
      role?: string;
      company?: string;
      image?: string;
      rating?: number;
      video_url?: string;
    }>;
  };
}
```

**Files**:
- Component: `templates_astro/src/components/sections/testimonial-slider.astro`
- Model: `src_py/config_models/sections.py` → `TestimonialSliderContent`

**Status**: implemented

---

### `reviews-section`

**Purpose**: Product/service reviews with ratings

**Variants**:
- `grid` - Review cards in grid
- `list` - Vertical list
- `summary` - Aggregate rating with highlights

**Schema.org**: `AggregateRating` + `Review[]`

**Status**: planned-p1

---

### `case-studies-grid`

**Purpose**: Case study/success story showcase

**Variants**:
- `grid` - Card grid
- `featured` - Featured case study highlight
- `list` - Detailed list view

**Schema.org**: `ItemList` of `Article`

**Status**: planned-p1

---

### `client-logos`

**Purpose**: Client/partner logos (alias for logo-cloud)

**Status**: planned-p1 (see logo-cloud)

---

### `trust-badges`

**Purpose**: Security/certification badges

**Variants**:
- `inline` - Horizontal row
- `grid` - Badge grid
- `footer` - Footer-optimized layout

**Status**: planned-p2

---

## People & Team

### `team-showcase`

**Purpose**: Display team members

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `ItemList` of `Person`

**Props**:
```typescript
interface Props {
  variant?: 'grid' | 'list' | 'carousel' | 'compact';
  content: {
    title?: string;
    subtitle?: string;
    members: Array<{
      name: string;
      slug: string;
      role: string;
      bio?: string;
      image?: string;
      email?: string;
      phone?: string;
      social?: {
        linkedin?: string;
        twitter?: string;
        instagram?: string;
      };
    }>;
  };
}
```

**Files**:
- Component: `templates_astro/src/components/sections/team-showcase.astro`
- Model: `src_py/config_models/sections.py` → `TeamShowcaseContent`

**Status**: implemented

---

### `person-profile`

**Purpose**: Single person profile (for detail pages)

**Variants**:
- `card` - Compact card
- `full` - Full page profile
- `sidebar` - Sidebar-optimized

**Schema.org**: `Person`

**Status**: planned-p1

---

### `author-bio`

**Purpose**: Blog post author information

**Variants**:
- `inline` - Inline with post
- `card` - Card format
- `full` - Full bio section

**Schema.org**: `Person`

**Status**: planned-p1

---

### `instructor-card`

**Purpose**: Instructor/coach profile (fitness/education)

**Variants**:
- `default` - Standard card
- `detailed` - With credentials/certifications
- `minimal` - Photo and name only

**Schema.org**: `Person`

**Status**: planned-p1

---

## Products & Services

### `pricing-table`

**Purpose**: Pricing tiers comparison

**Variants** (CSS-supported):
- `default` - Standard tier cards
- `comparison` - Feature comparison table

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `ItemList` of `Offer`

**Props**:
```typescript
interface Props {
  variant?: 'simple' | 'comparison' | 'featured' | 'toggle';
  content: {
    title?: string;
    subtitle?: string;
    billing_toggle?: {
      monthly_label: string;
      yearly_label: string;
      yearly_discount?: string;
    };
    tiers: Array<{
      name: string;
      slug: string;
      description?: string;
      price_monthly?: number;
      price_yearly?: number;
      price_display?: string;  // For "Contact us" or custom pricing
      currency: string;
      features: Array<{
        text: string;
        included: boolean;
        tooltip?: string;
      }>;
      cta: {
        text: string;
        url: string;
      };
      is_featured?: boolean;
      badge?: string;  // e.g., "Most Popular"
    }>;
  };
}
```

**YAML Example**:
```yaml
- type: "pricing-table"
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
        price_monthly: 0
        price_yearly: 0
        currency: "USD"
        features:
          - text: "5 projects"
            included: true
          - text: "Basic analytics"
            included: true
          - text: "Priority support"
            included: false
        cta:
          text: "Get Started"
          url: "/signup?plan=starter"
      - name: "Professional"
        slug: "professional"
        price_monthly: 29
        price_yearly: 290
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
        cta:
          text: "Start Free Trial"
          url: "/signup?plan=professional"
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/pricing-table.astro.j2`
- Model: `src_py/config_models/sections.py` → `PricingTableSectionContentModel`

---

### `service-grid`

**Purpose**: Services/offerings display

**Variants** (CSS-supported):
- `default` - Grid layout
- `list` - Vertical list

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `ItemList` of `Service`

**Props**:
```typescript
interface Props {
  variant?: 'grid' | 'list' | 'cards' | 'detailed';
  content: {
    title?: string;
    subtitle?: string;
    services: Array<{
      name: string;
      slug: string;
      description: string;
      icon?: string;
      image?: { src: string; alt: string };
      price?: { amount: number; currency: string; unit?: string };
      features?: string[];
      cta?: { text: string; url: string };
    }>;
  };
}
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/service-grid.astro.j2`
- Model: `src_py/config_models/sections.py` → `ServiceGridSectionContentModel`

---

### `product-grid`

**Purpose**: Product showcase grid

**Variants**:
- `grid` - Standard product grid
- `list` - List with details
- `featured` - Featured products highlight

**Schema.org**: `ItemList` of `Product`

**Status**: planned-p1

---

### `feature-comparison`

**Purpose**: Compare features across products/tiers

**Variants**:
- `table` - Comparison table
- `cards` - Side-by-side cards

**Schema.org**: `ItemList`

**Status**: planned-p1

---

## Blog & Content

### `blog-listing`

**Purpose**: Blog post grid/list with optional filtering

**Variants** (CSS-supported):
- `default` - Card grid
- `list` - Detailed list view

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `Blog` + `ItemList` of `BlogPosting`

**Props**:
```typescript
interface Props {
  variant?: 'grid' | 'list' | 'featured' | 'magazine';
  content: {
    title?: string;
    subtitle?: string;
    posts: Array<{
      title: string;
      slug: string;
      excerpt: string;
      featured_image?: { src: string; alt: string };
      author: {
        name: string;
        slug: string;
        image?: string;
      };
      date_published: string;  // ISO format
      categories?: string[];
      tags?: string[];
      reading_time?: number;
    }>;
    show_pagination?: boolean;
    posts_per_page?: number;
  };
}
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/blog-listing.astro.j2`
- Model: `src_py/config_models/sections.py` → `BlogListingSectionContentModel`

---

### `blog-post-card`

**Purpose**: Individual blog post card (used in listings)

**Variants**:
- `default` - Standard vertical card
- `horizontal` - Horizontal layout
- `minimal` - Title and date only
- `featured` - Large featured card

**Schema.org**: `BlogPosting`

**Status**: planned-p0

---

### `related-posts`

**Purpose**: Related/suggested posts section

**Variants**:
- `grid` - 3-4 column grid
- `list` - Compact list
- `sidebar` - Sidebar-optimized

**Schema.org**: `ItemList` of `BlogPosting`

**Status**: planned-p1

---

### `category-list`

**Purpose**: Blog category navigation

**Variants**:
- `grid` - Category cards
- `list` - Simple list
- `cloud` - Tag cloud style
- `sidebar` - Sidebar widget

**Schema.org**: `ItemList`

**Status**: planned-p1

---

## Scheduling & Booking

### `class-schedule`

**Purpose**: Weekly/daily class schedule (fitness, yoga, education)

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `Schedule` with `Event[]`

**Props**:
```typescript
interface Props {
  variant?: 'weekly' | 'daily' | 'list' | 'calendar';
  content: {
    title?: string;
    subtitle?: string;
    classes: Array<{
      name: string;
      slug: string;
      description?: string;
      instructor: {
        name: string;
        slug: string;
        image?: string;
      };
      day_of_week: number;  // 0-6 (Sunday-Saturday)
      start_time: string;   // "09:00"
      duration_minutes: number;
      location?: string;
      level?: string;       // "Beginner", "Intermediate", "Advanced"
      capacity?: number;
      spots_available?: number;
      booking_url?: string;
    }>;
  };
}
```

**YAML Example**:
```yaml
- type: "class-schedule"
  variant: "weekly"
  content:
    title: "Class Schedule"
    subtitle: "Join us for a transformative practice"
    classes:
      - name: "Morning Vinyasa"
        slug: "morning-vinyasa"
        instructor:
          name: "Sarah Johnson"
          slug: "sarah-johnson"
        day_of_week: 1  # Monday
        start_time: "07:00"
        duration_minutes: 60
        level: "All Levels"
        booking_url: "/book?class=morning-vinyasa"
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/class-schedule.astro.j2`
- Model: `src_py/config_models/sections.py` → `ClassScheduleSectionContentModel`

---

### `booking-form`

**Purpose**: Service/appointment booking form

**Variants**:
- `simple` - Basic form
- `with-calendar` - Date picker included
- `multi-step` - Wizard-style booking

**Status**: planned-p1

---

### `reservation-form`

**Purpose**: Restaurant/venue reservation

**Variants**:
- `simple` - Date, time, party size
- `with-time-slots` - Show available slots
- `with-special-requests` - Additional fields

**Status**: planned-p1

---

### `event-schedule`

**Purpose**: Conference/event agenda

**Variants**:
- `timeline` - Timeline view
- `grid` - Grid by track/room
- `accordion` - Collapsible by day

**Schema.org**: `Event[]`

**Status**: planned-p1

---

## Contact & Conversion

### `contact-form`

**Purpose**: Contact form with validation

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `ContactPoint`

**Props**:
```typescript
interface Props {
  variant?: 'default' | 'split' | 'minimal' | 'multi-step';
  content: {
    title?: string;
    subtitle?: string;
    form_action?: string;
    fields: Array<{
      name: string;
      type: 'text' | 'email' | 'tel' | 'textarea' | 'select' | 'checkbox' | 'radio';
      label: string;
      placeholder?: string;
      required?: boolean;
      options?: Array<{ label: string; value: string }>;
    }>;
    submit_button: { text: string };
    success_message?: string;
    privacy_text?: string;
  };
}
```

**Files**:
- Component: `templates_astro/src/components/sections/contact-form.astro`
- Model: `src_py/config_models/sections.py` → `ContactFormContent`

**Status**: implemented

---

### `contact-details`

**Purpose**: Display contact information

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `LocalBusiness` or `Organization`

**Files**:
- Component: `templates_astro/src/components/sections/contact-details.astro`
- Model: `src_py/config_models/sections.py` → `ContactDetailsContent`

**Status**: implemented

---

### `map-embed`

**Purpose**: Embedded map

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `Place` with `geo`

**Files**:
- Component: `templates_astro/src/components/sections/map-embed.astro`
- Model: `src_py/config_models/sections.py` → `MapEmbedContent`

**Status**: implemented

---

### `cta-banner`

**Purpose**: Call-to-action banner

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `WebPageElement`

**Files**:
- Component: `templates_astro/src/components/sections/cta-banner.astro`
- Model: `src_py/config_models/sections.py` → `CTABannerContent`

**Status**: implemented

---

### `newsletter-signup`

**Purpose**: Email newsletter subscription

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/newsletter-signup.astro.j2`
- Model: `src_py/config_models/sections.py` → `NewsletterSignupSectionContentModel`

---

### `lead-form`

**Purpose**: Lead capture form (more fields than contact)

**Variants**:
- `simple` - Basic fields
- `multi-field` - Many fields
- `multi-step` - Wizard flow

**Status**: planned-p1

---

### `quote-request`

**Purpose**: Service quote/estimate request

**Variants**:
- `simple` - Basic request
- `detailed` - With service selection
- `wizard` - Multi-step configurator

**Status**: planned-p1

---

## FAQ & Support

### `faq-section`

**Purpose**: Frequently asked questions with Schema.org FAQPage

**Variants** (CSS-supported):
- `default` only (no variant CSS exists)

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `FAQPage` with `mainEntity` array of `Question`

**Props**:
```typescript
interface Props {
  variant?: 'accordion' | 'list' | 'two-column' | 'categorized';
  content: {
    title?: string;
    subtitle?: string;
    categories?: Array<{
      name: string;
      items: Array<{ question: string; answer: string }>;
    }>;
    items?: Array<{
      question: string;
      answer: string;
    }>;
  };
}
```

**Files**:
- Component: `templates_astro/src/components/sections/faq-section.astro`
- Model: `src_py/config_models/sections.py` → `FAQSectionContent`

**Status**: implemented

---

## Restaurant Specific

### `menu-display`

**Purpose**: Restaurant menu with categories and items

**Variants** (CSS-supported):
- `default` - Category-based layout
- `grid` - Visual grid with images

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `Menu` with `hasMenuSection[]` and `MenuItem[]`

**Props**:
```typescript
interface Props {
  variant?: 'categories' | 'grid' | 'list' | 'pdf-link';
  content: {
    title?: string;
    subtitle?: string;
    pdf_url?: string;
    currency: string;
    categories: Array<{
      name: string;
      description?: string;
      items: Array<{
        name: string;
        description?: string;
        price: number;
        image?: { src: string; alt: string };
        dietary?: Array<'vegetarian' | 'vegan' | 'gluten-free' | 'spicy'>;
        featured?: boolean;
      }>;
    }>;
  };
}
```

**YAML Example**:
```yaml
- type: "menu-display"
  variant: "categories"
  content:
    title: "Our Menu"
    currency: "EUR"
    categories:
      - name: "Appetizers"
        items:
          - name: "Bruschetta"
            description: "Toasted bread with tomatoes and basil"
            price: 8.50
            dietary: ["vegetarian"]
          - name: "Calamari Fritti"
            description: "Crispy fried squid with aioli"
            price: 12.00
      - name: "Main Courses"
        items:
          - name: "Grilled Sea Bass"
            description: "Fresh catch with seasonal vegetables"
            price: 24.00
            featured: true
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/menu-display.astro.j2`
- Model: `src_py/config_models/sections.py` → `MenuDisplaySectionContentModel`

---

### `hours-display`

**Purpose**: Business hours display

**Variants** (CSS-supported):
- `default` - Basic list
- `detailed` - With special hours

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `OpeningHoursSpecification`

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/hours-display.astro.j2`
- Model: `src_py/config_models/sections.py` → `HoursDisplaySectionContentModel`

---

## Portfolio & Projects

### `portfolio-grid`

**Purpose**: Portfolio/work showcase

**Variants** (CSS-supported):
- `default` - Standard grid
- `masonry` - Masonry layout

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Schema.org**: `ItemList` of `CreativeWork`

**Props**:
```typescript
interface Props {
  variant?: 'grid' | 'masonry' | 'filterable' | 'slider';
  content: {
    title?: string;
    subtitle?: string;
    categories?: string[];  // For filter
    projects: Array<{
      title: string;
      slug: string;
      description?: string;
      category: string;
      thumbnail: { src: string; alt: string };
      client?: string;
      date?: string;
      url?: string;  // Link to detail or external
    }>;
  };
}
```

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/portfolio-grid.astro.j2`
- Model: `src_py/config_models/sections.py` → `PortfolioGridSectionContentModel`

---

### `project-detail`

**Purpose**: Single project/case study detail

**Variants**:
- `default` - Standard layout
- `gallery` - Image-focused
- `case-study` - Problem/solution format

**Schema.org**: `CreativeWork`

**Status**: planned-p1

---

## Location & Maps

### `locations-grid`

**Purpose**: Multiple location display

**Variants**:
- `grid` - Location cards
- `list` - Detailed list
- `map-with-list` - Interactive map + list

**Schema.org**: `ItemList` of `Place`

**Status**: planned-p1

---

## Jobs & Careers

### `job-listings`

**Purpose**: Job openings display

**Variants**:
- `list` - Simple list
- `grid` - Card grid
- `categorized` - By department

**Schema.org**: `ItemList` of `JobPosting`

**Status**: planned-p2

---

## Events & Conferences

### `speakers-grid`

**Purpose**: Event speaker showcase

**Variants**:
- `grid` - Speaker cards
- `featured` - Keynote highlight
- `carousel` - Horizontal scroll

**Schema.org**: `ItemList` of `Person`

**Status**: planned-p2

---

### `agenda-schedule`

**Purpose**: Event/conference agenda

**Variants**:
- `timeline` - Vertical timeline
- `accordion` - Collapsible by day/track
- `tabs` - Tab per day

**Schema.org**: `Event` with `subEvent[]`

**Status**: planned-p2

---

### `ticket-pricing`

**Purpose**: Event ticket tiers

**Variants**:
- `tiers` - Tier cards
- `comparison` - Feature comparison
- `early-bird` - With countdown

**Schema.org**: `ItemList` of `Offer`

**Status**: planned-p2

---

## Integrations

### `social-links`

**Purpose**: Social media profile links

**Variants** (CSS-supported):
- `default` - Icon-only links
- `buttons` - Full button style
- `icons-only` - Compact icons

> See `docs/ai-config-creation-guide/COMPONENT-VARIANTS.md` for all variant details

**Status**: implemented

**Files**:
- Component: `templates_astro/src/components/sections/social-links.astro.j2`
- Model: `src_py/config_models/sections.py` → `SocialLinksSectionContentModel`

---

## Adding New Components

### Checklist

1. [ ] Add entry to this registry with `status: planned-pX`
2. [ ] Create Pydantic model in `src_py/config_models/sections.py`
3. [ ] Add to `SectionContentType` union
4. [ ] Create Astro component in `templates_astro/src/components/sections/`
5. [ ] Add structured data generation in `src_py/generator/data_preparer.py`
6. [ ] Add styles in `config/master.css` with variant support
7. [ ] Create example YAML config
8. [ ] Test all variants
9. [ ] Update this registry: `status: implemented`
10. [ ] Update CHANGELOG.md

### Priority Guidelines

| Priority | When to Use |
|----------|-------------|
| P0 | Core component needed by most websites |
| P1 | Important but not universally needed |
| P2 | Specialized or industry-specific |
| P3 | Nice-to-have, integrations |
