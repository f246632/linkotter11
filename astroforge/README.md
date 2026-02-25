# ASTROFORGE

**A Web Framework for the AI Era**

ASTROFORGE is a configuration-driven static site generator that produces SEO-perfect, multilingual websites. AI agents create websites via YAML configurations without touching code, while humans maintain full control over the codebase.

[![License: GPLv3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Code Quality](https://github.com/tejl/astroforge/workflows/Code%20Quality/badge.svg)](https://github.com/tejl/astroforge/actions)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/)
[![Code style: Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Type checked: MyPy](https://img.shields.io/badge/type%20checked-mypy-blue.svg)](http://mypy-lang.org/)
[![Coverage: 86%](https://img.shields.io/badge/coverage-86%25-brightgreen.svg)](https://github.com/tejl/astroforge)

---

## Why ASTROFORGE?

- **AI-Safe**: AI creates websites via config, never touching source code
- **SEO-First**: Built-in Schema.org structured data for every component
- **Multilingual-Native**: Translated URLs, content, and hreflang tags
- **Single CSS File**: All styling in `master.css` for easy theming
- **Validated**: Configs validated before build, catching errors early

Read the full vision in the [WHITEPAPER](docs/WHITEPAPER.md).

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- pnpm (`npm install -g pnpm`)
- [just](https://github.com/casey/just) command runner (recommended)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/astroforge.git
cd astroforge

# Install Python dependencies
pip install -r requirements.txt

# That's it! No npm install needed - it's handled automatically
```

### Create Your First Site

1. **Create a project folder**:
   ```bash
   mkdir -p config/my-website/pages
   ```

2. **Create site configuration** (`config/my-website/site_config.yaml`):
   ```yaml
   project_name: my_website
   site_domain: https://example.com
   site_name: "My Website"
   author: "Your Name"

   languages:
     - code: en
       name: English
       og_locale: en_US

   site_identity:
     type: "LocalBusiness"
     name: "My Business"
     description: "What we do"
   ```

3. **Create a page** (`config/my-website/pages/home.yaml`):
   ```yaml
   page_id: "home"

   en:
     slug: ""
     seo:
       title: "Welcome | My Website"
       meta_description: "Welcome to our website"
     sections:
       - type: "hero"
         id: "hero-main"
         variant: "default"
         content:
           headline: "Welcome to My Website"
           subheadline: "We help you succeed"
           buttons:
             - type: "primary"
               text: "Get Started"
               url: "/contact/"
   ```

4. **Build the site**:
   ```bash
   just web my-website
   ```

5. **View the result**:
   ```bash
   just run my-website
   ```
   Open http://localhost:4321 in your browser.

---

## Project Structure

```
ASTROFORGE-FRAMEWORK/
├── config/                     # Your website configurations
│   ├── master.css              # Global styles for all sites
│   ├── fitness-coach/          # Example project
│   │   ├── site_config.yaml    # Site identity and settings
│   │   └── pages/              # Page configurations
│   │       ├── home.yaml
│   │       ├── about.yaml
│   │       ├── contact.yaml
│   │       ├── blog.yaml       # Collection page (has collection_type field)
│   │       └── blog-colllection/  # Collection items (3 L's, not 2)
│   │           └── post-1.yaml
│   └── component-showcase/     # Component demo site
│
├── src_py/                     # Python generator
│   ├── config_models/          # Pydantic validation models
│   │   ├── site.py             # Site config model
│   │   ├── page.py             # Page config model
│   │   └── sections.py         # All section models
│   ├── generator/              # Generation logic
│   │   ├── main.py             # Orchestrator
│   │   ├── data_preparer.py    # Structured data generation
│   │   └── templating.py       # Jinja2 rendering
│   └── jsonld/                 # Schema.org JSON-LD library
│       ├── builder.py          # High-level API
│       ├── base.py             # Base class with utilities
│       └── types/              # 28 schema modules (150+ types)
│
├── templates_astro/            # Astro templates
│   ├── public/
│   │   └── placeholder/        # Default OG images, logos, favicons
│   └── src/
│       ├── components/         # Reusable components
│       │   └── sections/       # Section components
│       ├── layouts/            # Page layouts
│       └── pages/              # Page templates
│
├── scripts/                    # Utility scripts
│   └── validators/             # Validation system
│
├── output/                     # Generated sites (gitignored)
│   └── <project>/
│       ├── dist/               # Static HTML (deploy this)
│       └── source_code/        # Full Astro project
│
├── docs/                       # Documentation
│   ├── WHITEPAPER.md           # Project vision
│   ├── developer-guide/        # For framework developers
│   ├── ai-config-creation-guide/  # For AI creating configs
│   ├── adr/                    # Architecture decisions
│   └── project-management/     # Roadmap and planning
│
└── .claude/                    # AI operational rules
    └── CLAUDE.md               # Claude Code briefing
```

---

## Commands

### Generation & Development

| Command | Description |
|---------|-------------|
| `just web` | Generate all projects |
| `just web <project>` | Generate specific project |
| `just run <project>` | Start dev server for project |
| `just clean` | Clean output directories |

### Validation

| Command | Description |
|---------|-------------|
| `just validate` | Full validation (config + output + structured data) |
| `just validate <project>` | Validate specific project |
| `just ai-check <project>` | Quick AI syntax check |
| `just test-schemas` | Test structured data with sdtt |
| `just test-schemas-strict` | Strict mode (warnings = errors) |

### Precompiler & Opportunities

| Command | Description |
|---------|-------------|
| `just precompile` | Run precompiler on all projects |
| `just drafts` | Show draft file paths |
| `just drafts <project>` | Show drafts for specific project |
| `just opportunities` | Show link opportunities with code context |
| `just opportunities <project>` | Show opportunities for specific project |
| `just show-all` | Show both drafts and opportunities |

### Visualization

| Command | Description |
|---------|-------------|
| `just visualize <project>` | Interactive 3D visualization |
| `just visualize-export <project>` | Export graph data as JSON |

---

## Documentation

### For Everyone

| Document | Description |
|----------|-------------|
| [WHITEPAPER](docs/WHITEPAPER.md) | Project vision and philosophy |

### For AI Agents Creating Websites

| Document | Description |
|----------|-------------|
| [AI Config Guide](docs/ai-config-creation-guide/README.md) | How to create website configs |
| [Component Catalog](docs/ai-config-creation-guide/COMPONENT-CATALOG.md) | All available components |
| [Component Variants](docs/ai-config-creation-guide/COMPONENT-VARIANTS.md) | CSS variant reference |
| [Schema Reference](docs/ai-config-creation-guide/SCHEMA-REFERENCE.md) | Schema.org types for collections |
| [Syntax Rules](docs/ai-config-creation-guide/SYNTAX-RULES.md) | Config syntax rules |
| [Sample Configs](docs/ai-config-creation-guide/sample-configs/) | Working examples |

### For Developers Working on the Framework

| Document | Description |
|----------|-------------|
| [Developer Guide](docs/developer-guide/README.md) | Coding conventions and architecture |
| [Development Protocols](docs/developer-guide/DEVELOPMENT-PROTOCOLS.md) | Step-by-step workflows |
| [Image Assets & Favicons](docs/developer-guide/IMAGE-ASSETS.md) | OG images, logos, favicon system |
| [JSON-LD Library](docs/developer-guide/JSONLD-LIBRARY.md) | Schema.org structured data API |
| [Schema Coverage](docs/SCHEMA-ORG-COVERAGE.md) | All 150+ supported Schema.org types |
| [Gotchas](docs/developer-guide/GOTCHAS.md) | Common pitfalls and solutions |
| [Patterns](docs/developer-guide/PATTERNS.md) | Code patterns and best practices |
| [ADRs](docs/adr/README.md) | Architecture Decision Records |

### For Project Management

| Document | Description |
|----------|-------------|
| [Roadmap](docs/project-management/ROADMAP.md) | Long-term development plan |
| [Backlog](docs/project-management/BACKLOG.md) | Task queue |
| [Current Sprint](docs/project-management/CURRENT-SPRINT.md) | Active work |

---

## Features

### 33+ Built-in Components

All components include:
- Pydantic validation
- Schema.org structured data
- Multiple styling variants
- Full multilingual support

**Categories**:
- Navigation: Header, Footer, Breadcrumbs
- Hero & Intro: Hero, Page Header, Intro Section
- Content: Rich Text, Feature Grid, Stats, Timeline, FAQ, Accordion, Tabs
- Media: Image Gallery, Video Embed, Logo Cloud
- Services: Pricing Table, Service Grid, Menu Display
- Blog: Blog Listing, Category Pages, Tag Archives, Author Pages
- Contact: Contact Form, Contact Details, Map Embed, CTA Banner
- Social Proof: Testimonials, Team Showcase
- Scheduling: Class Schedule, Hours Display
- Portfolio: Portfolio Grid

See the [Component Catalog](docs/ai-config-creation-guide/COMPONENT-CATALOG.md) for complete documentation.

### SEO Built-In

Every page automatically includes:
- Schema.org JSON-LD structured data
- Canonical URLs
- Hreflang tags for all languages
- Open Graph meta tags
- Twitter Card meta tags
- Sitemap.xml

### JSON-LD Schema Library

Comprehensive Schema.org structured data generation with **160+ types** across 36 modules:

```python
from src_py.jsonld import JsonLdBuilder

builder = JsonLdBuilder.from_strings("https://example.com", "My Site")
schema = builder.build_for_schema_type(
    schema_type="Restaurant",
    item=item_data,
    lang_content=content,
    lang_code="en",
    url="/restaurant/"
)
```

**Supported Categories**:
- **Articles**: BlogPosting, NewsArticle, Article
- **Commerce**: Product, Offer, AggregateOffer
- **Places**: TouristAttraction, Accommodation, Landmark
- **Local Business**: Restaurant, Hotel, Store, Pharmacy
- **Entertainment**: Movie, TVSeries, MusicRecording, VideoGame, Podcast
- **Educational**: CollegeOrUniversity, LearningResource, Course
- **Medical**: Hospital, Physician, Drug, MedicalCondition
- **Vehicle**: Car, Motorcycle, Boat
- **Media**: VideoObject, ImageObject, AudioObject
- **Google Rich Results**: ProfilePage, Dataset, QAPage, DiscussionForum, VacationRental, Speakable, PaywalledContent

See [JSON-LD Library Reference](docs/developer-guide/JSONLD-LIBRARY.md) and [Schema Coverage](docs/SCHEMA-ORG-COVERAGE.md) for complete documentation.

### Multilingual Support

- Translated URLs (`/about/` vs `/hr/o-nama/`)
- Per-language content in single files
- Automatic hreflang generation
- Translation synchronization validation
- RTL language support ready

### Validation System

Six-phase validation catches errors before deployment:

1. **Config Validation**: Schema correctness, required fields, translation sync
2. **Comprehensive Validation**: 12 cross-cutting checks (slugs, URLs, references, SEO)
3. **Collection Validation**: Listing pages, URL hierarchy, no orphan pages
4. **Output Validation**: HTML structure, SEO tags, broken link detection
5. **Structured Data Validation**: JSON-LD completeness and validity
6. **Style Validation**: Missing CSS classes, component structure

The validation system catches:
- Duplicate slugs and URL collisions
- Missing tag/author/category references
- Incorrect language prefixes in URLs
- SEO title/description length issues
- Missing image alt text
- And more...

---

## How It Works

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   YAML Config   │ ──▶ │ Pydantic Models  │ ──▶ │ Jinja2 Render   │
│                 │     │ (Validation)     │     │ (Astro Files)   │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                                         │
                                                         ▼
                        ┌──────────────────┐     ┌─────────────────┐
                        │  Deployable      │ ◀── │  Astro Build    │
                        │  Static Site     │     │  (HTML/CSS/JS)  │
                        └──────────────────┘     └─────────────────┘
```

1. **Configure**: Write YAML files describing your site
2. **Validate**: Pydantic models enforce correctness
3. **Generate**: Python + Jinja2 creates Astro source files
4. **Build**: Astro compiles to static HTML
5. **Deploy**: Upload the `dist/` folder anywhere

---

## Example Sites

The repository includes example configurations:

| Project | Description |
|---------|-------------|
| `fitness-coach/` | Personal trainer website with blog |
| `component-showcase/` | Demo of all components |

Generate them with:
```bash
just web fitness-coach
just web component-showcase
```

---

## Contributing

1. Read the [Developer Guide](docs/developer-guide/README.md)
2. Check the [Backlog](docs/project-management/BACKLOG.md) for tasks
3. Follow coding conventions in [Patterns](docs/developer-guide/PATTERNS.md)
4. Avoid [Gotchas](docs/developer-guide/GOTCHAS.md)
5. Run `just validate` before committing

---

## License

This project is dual-licensed:

1. **GNU General Public License v3.0 (GPLv3)** for open-source use
2. **Commercial License** for proprietary use (contact author)

See [LICENSE](LICENSE) for details.

---

## MCP Config Creator (Experimental)

**ASTROFORGE now includes an AI-powered config creation system via Model Context Protocol (MCP).**

### What is MCP Config Creator?

An experimental tool that enables Claude Code to:
- Query Pydantic model schemas directly
- Generate valid YAML configs from natural language
- Visualize config structure in a 2D canvas
- Validate configs before generation

### Quick Start

1. **Configure MCP Server** (one-time setup):
   ```bash
   poetry run python scripts/configure_mcp.py
   ```

2. **Restart Claude Code** to activate the MCP server

3. **Start Canvas Viewer**:
   ```bash
   cd editor/backend
   poetry run python main.py
   ```
   Open `http://localhost:8000` in your browser

4. **Ask Claude Code**:
   > "List all ASTROFORGE models"
   >
   > "Show me the schema for SiteConfigModel"
   >
   > "Create a config for TEJL agency website"

### Documentation

- **MCP Server**: See [`src_py/mcp_server/README.md`](src_py/mcp_server/README.md)
- **Canvas Viewer**: See [`editor/README.md`](editor/README.md)
- **Architecture**: See Phase 2 implementation plan

### Status

🚧 **MVP in Progress** - Core MCP server functional, canvas viewer operational, end-to-end testing pending.

**Backed up code**: Original Astro-based generator safely archived in `old_core/`

---

## Acknowledgments

Built with:
- [Astro](https://astro.build) - Static site framework
- [Tailwind CSS](https://tailwindcss.com) - Utility-first CSS
- [Pydantic](https://pydantic.dev) - Data validation
- [Jinja2](https://jinja.palletsprojects.com) - Template engine

---

*ASTROFORGE - A Web Framework for the AI Era*
