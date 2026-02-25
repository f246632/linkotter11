.. ASTROFORGE documentation master file

ASTROFORGE Documentation
========================

Welcome to ASTROFORGE's documentation. ASTROFORGE is an enterprise precompiler framework that transforms YAML configs into production-ready Astro websites with full SEO, multilingual support, and Schema.org structured data.

.. toctree::
   :maxdepth: 2
   :caption: Contents:

   api/index

Overview
--------

ASTROFORGE is a Web Framework for the AI Era - a configuration-driven static site generator that enables:

* Multi-tenant website generation
* Universal collection system (any schema type)
* 150+ Schema.org types supported
* Full SEO automation (canonical, hreflang, meta)
* Multilingual content management
* Sales funnel integration
* Opportunity detection via precompiler

Key Features
------------

* **Configuration-Driven**: Define your entire website structure in YAML
* **Type-Safe**: Pydantic v2 models ensure configuration validity
* **SEO-First**: Automatic canonical tags, hreflang, and meta generation
* **Schema.org**: Rich structured data for all content types
* **Multilingual**: First-class support for multiple languages
* **Universal Collections**: Works with any content schema type

Architecture
------------

ASTROFORGE follows a precompiler architecture:

1. **Configuration Layer**: YAML files define site structure and content
2. **Validation Layer**: Pydantic models validate and type-check configs
3. **Generation Layer**: Python generator creates Astro components
4. **Build Layer**: Astro builds static HTML from generated components

Technology Stack
----------------

* **Backend**: Python 3.14
* **Frontend**: Astro 5+, Tailwind CSS 4+
* **Templating**: Jinja2
* **Validation**: Pydantic v2
* **Build**: pnpm, Docker
* **Testing**: pytest

Project Information
-------------------

:Version: 2.1.0
:License: GPL-3.0-or-later
:Authors: TEJL Development Team
:Repository: https://github.com/your-org/astroforge

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
