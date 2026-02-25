"""ASTROFORGE Python Package - Static Site Generation Framework.

ASTROFORGE is a modern, type-safe static site generation framework that combines the
power of Pydantic data validation with Astro's rendering engine. This package contains
all Python-based infrastructure including configuration models, schema validation,
and MCP server capabilities.

Package Architecture
====================

This package is organized into four major subsystems:

config_models: Type-Safe Configuration System
    The heart of ASTROFORGE. Contains 100+ Pydantic models for:
    - Site-wide configuration (SiteConfigModel, navigation, footer, etc.)
    - Page configuration (PageConfigFileStructure, multilingual content)
    - Section models (50+ section types covering every web design need)
    - Common data structures (ButtonModel, LanguageModel, etc.)
    - Collection models (BlogPostModel, AuthorModel, etc.)

    All models enforce strict validation (extra='forbid') and provide:
    - Comprehensive docstrings with examples
    - Type safety with Python 3.14+ syntax
    - Schema.org structured data mapping
    - Multilingual support via LanguageModel
    - Field-level validation with Pydantic

    Entry point: from src_py.config_models import *

generator: Static Site Generation Logic
    Processes validated YAML configurations and generates static HTML:
    - SiteGenerator: Main orchestrator for full site generation
    - Section rendering with Schema.org data injection
    - Collection page generation (blog listings, categories, tags)
    - URL flattening and slug management
    - Multilingual site generation

    Entry point: from src_py.generator import SiteGenerator

mcp_server: Model Control Protocol Server
    FastMCP server exposing ASTROFORGE capabilities to AI assistants:
    - Auto-discovered Pydantic models as resources
    - JSON schema generation from models
    - Example configurations for all section types
    - Catalog of Schema.org types
    - Real-time sync via `just mcp-sync`

    Entry point: poetry run python -m src_py.mcp_server

Core Features
=============

1. **Type Safety**
   - All YAML configurations validated against Pydantic models
   - Compile-time error detection prevents runtime failures
   - IDE autocomplete and type hints throughout

2. **Schema.org Integration**
   - Automatic structured data injection into generated HTML
   - Google rich results enabled (FAQPage, Product, Recipe, etc.)
   - SEO best practices built-in

3. **Multilingual Support**
   - Native i18n via LanguageModel (dict[str, str])
   - Per-page language support
   - Automatic hreflang and canonical tag generation

4. **Collection Management**
   - Blog posts, portfolios, team members, and more
   - Automatic listing page generation
   - Category and tag archives with pagination
   - Related content recommendations

5. **Configuration-Driven**
   - No coding required for site creation
   - YAML-based, human-readable configs
   - MCP server enables AI-assisted config generation

Python Version Requirements
===========================

- Python 3.14.2+ (modern syntax and features)
- Pydantic v2+ (with Field descriptors)
- Uses modern type hints: list[T], dict[K,V], str | None

Modern Python Features Used
============================

- PEP 649 type hints without quotes
- Discriminated unions with Literal types
- Modern union syntax with | operator
- Generic type annotations
- Type narrowing with isinstance()

Usage Examples
==============

Basic site generation::

    from src_py.config_models import SiteConfigModel, PageConfigFileStructure
    from src_py.generator import SiteGenerator

    # Load and validate configuration
    with open('config/my-site/site_config.yaml') as f:
        site_config = SiteConfigModel.model_validate(yaml.safe_load(f))

    # Generate the site
    generator = SiteGenerator(site_config)
    generator.generate()

Creating section configurations::

    from src_py.config_models.sections import (
        HeroSectionContentModel,
        FeatureGridSectionContentModel,
        SectionModel
    )

    hero = SectionModel(
        type='hero',
        id='main-hero',
        content=HeroSectionContentModel(
            headline='Welcome',
            buttons=[{'text': 'Get Started', 'url': '/docs'}]
        )
    )

Working with multilingual content::

    from src_py.config_models.common import LanguageModel
    from src_py.config_models.sections import PageHeaderSectionContentModel

    header = PageHeaderSectionContentModel(
        title=LanguageModel(en='About Us', es='Acerca de Nosotros'),
        description=LanguageModel(
            en='Learn more about our company',
            es='Aprende más sobre nuestra empresa'
        )
    )

Documentation References
=========================

- PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ - Configuration creation guide
- PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md - Development standards
- PROJECT-INTERNAL/ARCHITECTURE/ - Architecture decision records
- templates_astro/ - Astro component implementations
- config/ - Example site configurations

Module Exports
==============

Main entry points for imports:

    # Configuration models
    from src_py.config_models import *

    # Specific model groups
    from src_py.config_models.site import SiteConfigModel
    from src_py.config_models.sections import SectionModel
    from src_py.config_models.collections import BlogPostModel

    # Generator
    from src_py.generator import SiteGenerator

    # MCP server
    from src_py.mcp_server import main, mcp

See Also
========

- README.md - Project overview
- CLAUDE.md - AI development protocols
- PROJECT-INTERNAL/DOCUMENTS/WHITEPAPER.md - Project vision
- PROJECT-INTERNAL/DOCUMENTS/PROJECT-ELABORATION.md - Development roadmap
"""

__version__ = "1.0.0"
__author__ = "ASTROFORGE Team"

__all__ = [
    "__version__",
    "__author__",
]
