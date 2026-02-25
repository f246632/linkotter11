src\_py.model\_builder package
==============================

The MODEL Compiler system - transforms YAML configurations into framework-agnostic WebsiteModel instances.

Overview
--------

The ``model_builder`` package provides a complete pipeline for compiling website configurations
into fully-resolved MODEL files that can be consumed by any framework (Astro, Next.js, Hugo, etc.).

**Key Components:**

* **model_schema** - Pydantic models defining the WebsiteModel structure
* **resolver** - Resolution engine for URLs, references, and content
* **compiler** - Main compilation pipeline orchestrator
* **validators** - Integrity checks for compiled MODELs
* **diff** - MODEL comparison and change detection tools

**Compilation Pipeline:**

1. Load site_config.yaml and all page configs
2. Initialize ResolutionEngine with loaded configs
3. Resolve all pages (URLs, head tags, sections, navigation)
4. Build asset manifest and generate sitemaps
5. Create WebsiteModel with all resolved data
6. Write to JSON (development) or MessagePack (production)

Module contents
---------------

.. automodule:: src_py.model_builder
   :members:
   :undoc-members:
   :show-inheritance:

Submodules
----------

.. toctree::
   :maxdepth: 1

   src_py.model_builder.model_schema
   src_py.model_builder.resolver
   src_py.model_builder.compiler
   src_py.model_builder.validators
   src_py.model_builder.diff

model\_schema module
--------------------

Pydantic v2 models for the WebsiteModel structure.

.. automodule:: src_py.model_builder.model_schema
   :members:
   :undoc-members:
   :show-inheritance:

**Key Classes:**

* ``WebsiteModel`` - Top-level MODEL containing all website data
* ``ResolvedPage`` - Fully resolved page with URL, head, sections, navigation
* ``ResolvedHead`` - Complete head tags (title, meta, OG, Twitter, JSON-LD)
* ``ResolvedURL`` - Multilingual URLs with canonical and hreflang
* ``ResolvedSection`` - Fully resolved section data (no references)
* ``ModelMeta`` - MODEL metadata (version, timestamp, languages)
* ``AssetManifest`` - Asset registry (images, fonts)

resolver module
---------------

Resolution engine for transforming configs into fully-resolved MODELs.

.. automodule:: src_py.model_builder.resolver
   :members:
   :undoc-members:
   :show-inheritance:

**Core Operations:**

* URL resolution (multilingual, canonical, hreflang)
* Reference resolution (deep recursive expansion)
* JSON-LD generation (Schema.org structured data)
* Head tag generation (meta, OG, Twitter per language)
* Breadcrumb generation (virtual hierarchy, ADR-005)
* Section resolution (deep reference expansion)
* Collection resolution (recursive item processing)
* Navigation resolution (mega menus, per-route overrides)

**Performance:**

* O(1) page lookups via indexed caching
* <100ms per page resolution (cached)

compiler module
---------------

Main compilation pipeline orchestrator.

.. automodule:: src_py.model_builder.compiler
   :members:
   :undoc-members:
   :show-inheritance:

**Features:**

* Config loading with recursive page discovery
* ResolutionEngine integration
* Asset manifest builder (images, fonts)
* Sitemap generator (per-language, noindex filtering)
* JSON output (human-readable, pretty-printed)
* MessagePack output (binary, production)
* Incremental compilation (hash-based change detection)
* Compilation statistics tracking

**Usage Example:**

.. code-block:: python

   from pathlib import Path
   from src_py.model_builder.compiler import ModelCompiler

   # Initialize compiler
   compiler = ModelCompiler(
       config_dir=Path("config/my-site"),
       output_dir=Path("output")
   )

   # Compile to JSON (development)
   model = compiler.compile(output_format="json")

   # Compile to MessagePack (production)
   model = compiler.compile(output_format="msgpack")

   # Incremental compilation
   stats = compiler.compile(incremental=True)
   print(f"Changed: {stats.pages_changed}, Total: {stats.total_pages}")

validators module
-----------------

Comprehensive validation suite for MODEL integrity.

.. automodule:: src_py.model_builder.validators
   :members:
   :undoc-members:
   :show-inheritance:

**Validation Categories:**

* URL uniqueness (per-language duplicate detection)
* Internal references (broken link detection)
* Translations (missing URL/hreflang detection)
* Schema.org (JSON-LD structure validation)
* Assets (missing asset detection)
* Navigation (structure integrity)
* Sitemaps (URL consistency)

**Usage Example:**

.. code-block:: python

   from src_py.model_builder.validators import ModelValidator

   # Create validator
   validator = ModelValidator(model)

   # Run all validations
   report = validator.validate()

   # Check for errors
   if report.has_errors():
       for issue in report.get_by_severity("ERROR"):
           print(f"Error in {issue.category}: {issue.message}")

   # Export report
   json_report = report.to_json()

diff module
-----------

MODEL comparison and change detection tools.

.. automodule:: src_py.model_builder.diff
   :members:
   :undoc-members:
   :show-inheritance:

**Features:**

* Deep comparison of WebsiteModel instances
* Page-level change detection
* Section-level change tracking
* URL, head, and content comparison
* JSON and text summary export

**Usage Example:**

.. code-block:: python

   from src_py.model_builder.diff import ModelDiff
   from src_py.cli.model_inspector import ModelLoader

   # Load two MODELs
   old_model = ModelLoader.load(Path("old.msgpack"))
   new_model = ModelLoader.load(Path("new.msgpack"))

   # Generate diff
   diff_engine = ModelDiff()
   report = diff_engine.diff(old_model, new_model)

   # Print summary
   print(report.to_text_summary())

   # Export JSON
   json_diff = report.to_json()

See Also
--------

* :doc:`../guides/model-compiler` - MODEL Compiler User Guide
* :doc:`src_py.cli` - CLI tools for MODEL inspection
* :ref:`ADR-013 <adr-013>` - MODEL Architecture Decision Record
