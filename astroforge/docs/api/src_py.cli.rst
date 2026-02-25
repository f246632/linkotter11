src\_py.cli package
===================

Command-line interface for MODEL inspection and analysis.

Overview
--------

The ``cli`` package provides command-line tools for querying, inspecting, and comparing
compiled WebsiteModel files. These tools are useful for:

* **Development** - Inspecting MODELs during development
* **Debugging** - Understanding MODEL structure and content
* **CI/CD** - Validating MODELs before deployment
* **Change Detection** - Comparing MODELs between builds

**CLI Entry Point:**

.. code-block:: bash

   poetry run python -m src_py.cli.model_inspector --help

**Commands:**

* ``inspect`` - Show MODEL summary, page details, statistics
* ``query`` - Filter pages with expressions
* ``diff`` - Compare two MODELs

Module contents
---------------

.. automodule:: src_py.cli
   :members:
   :undoc-members:
   :show-inheritance:

Submodules
----------

.. toctree::
   :maxdepth: 1

   src_py.cli.model_inspector
   src_py.cli.formatters

model\_inspector module
-----------------------

Main CLI implementation with Click commands.

.. automodule:: src_py.cli.model_inspector
   :members:
   :undoc-members:
   :show-inheritance:

**Key Classes:**

* ``ModelLoader`` - Load .msgpack or .json MODEL files
* ``ModelInspector`` - Query and inspect MODEL contents

ModelLoader
~~~~~~~~~~~

Load MODEL files with automatic format detection.

**Supported Formats:**

* ``.msgpack`` - Binary MessagePack format (production)
* ``.json`` - JSON format (development)

**Usage Example:**

.. code-block:: python

   from pathlib import Path
   from src_py.cli.model_inspector import ModelLoader

   # Auto-detect format and load
   model = ModelLoader.load(Path("output/model.msgpack"))
   print(f"Loaded {len(model.pages)} pages")

   # Load JSON
   model = ModelLoader.load(Path("output/model.json"))

ModelInspector
~~~~~~~~~~~~~~

Query and inspect MODEL contents.

**Methods:**

* ``get_page(page_id)`` - Get page by ID
* ``list_pages()`` - List all pages with summary info
* ``get_navigation()`` - Extract navigation structure
* ``get_schema_types()`` - Get all Schema.org types used
* ``get_stats()`` - Calculate MODEL statistics
* ``query_pages(filter_expr)`` - Query pages with filters

**Filter Expressions:**

* ``type=<value>`` - Filter by page type (e.g., ``type=collection``)
* ``has_<field>`` - Check if field exists and is non-empty (e.g., ``has_breadcrumbs``)
* ``language=<code>`` - Check if language is available (e.g., ``language=hr``)

**Usage Example:**

.. code-block:: python

   from src_py.cli.model_inspector import ModelInspector, ModelLoader

   # Load and inspect
   model = ModelLoader.load(Path("output/model.msgpack"))
   inspector = ModelInspector(model)

   # Get specific page
   page = inspector.get_page("home")
   print(f"Home page: {page.head.title}")

   # Query pages
   collections = inspector.query_pages("type=collection")
   print(f"Found {len(collections)} collection pages")

   # Get statistics
   stats = inspector.get_stats()
   print(f"Total pages: {stats['total_pages']}")
   print(f"Languages: {stats['languages']}")

CLI Commands
~~~~~~~~~~~~

**inspect command:**

Show MODEL summary, page details, or statistics.

.. code-block:: bash

   # Show MODEL summary
   astroforge-model inspect output/model.msgpack

   # Show specific page
   astroforge-model inspect output/model.msgpack --page home

   # List all pages
   astroforge-model inspect output/model.msgpack --list-pages

   # Show Schema.org types
   astroforge-model inspect output/model.msgpack --schema-types

   # Show statistics
   astroforge-model inspect output/model.msgpack --stats

   # JSON output
   astroforge-model inspect output/model.msgpack --format json

**query command:**

Filter pages with expressions.

.. code-block:: bash

   # Find collection pages
   astroforge-model query output/model.msgpack --filter "type=collection"

   # Find pages with breadcrumbs
   astroforge-model query output/model.msgpack --filter "has_breadcrumbs"

   # Find pages with Croatian language
   astroforge-model query output/model.msgpack --filter "language=hr"

   # JSON output
   astroforge-model query output/model.msgpack --filter "type=regular" --format json

**diff command:**

Compare two MODELs and show changes.

.. code-block:: bash

   # Compare two MODELs
   astroforge-model diff old.msgpack new.msgpack

   # JSON diff
   astroforge-model diff old.msgpack new.msgpack --format json

   # Save diff to file
   astroforge-model diff old.msgpack new.msgpack --output diff-report.txt

formatters module
-----------------

Output formatters for CLI (JSON, YAML, Rich text).

.. automodule:: src_py.cli.formatters
   :members:
   :undoc-members:
   :show-inheritance:

**Key Class:**

* ``OutputFormatter`` - Format CLI output in various formats

**Supported Formats:**

* **JSON** - Machine-readable, structured output
* **YAML** - Human-readable, structured output
* **Text** - Rich terminal formatting with colors, tables, trees

**Usage Example:**

.. code-block:: python

   from rich.console import Console
   from src_py.cli.formatters import OutputFormatter

   console = Console()
   formatter = OutputFormatter(console)

   # Format as JSON
   json_output = formatter.format_json(data)
   print(json_output)

   # Format as YAML
   yaml_output = formatter.format_yaml(data)
   print(yaml_output)

   # Format as Rich table
   formatter.format_page_list(pages)

   # Format as Rich tree
   formatter.format_stats(stats)

See Also
--------

* :doc:`../guides/model-inspector-cli` - MODEL Inspector CLI User Guide
* :doc:`src_py.model_builder` - MODEL Compiler API
* :ref:`WO-030 <wo-030>` - MODEL Inspector CLI Work Order
