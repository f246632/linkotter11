.. _api:

API Reference
=============

This section contains the complete API reference for ASTROFORGE.

.. toctree::
   :maxdepth: 2
   :caption: API Modules:

   src_py

Core Modules
------------

The ASTROFORGE codebase is organized into the following main modules:

model_builder
~~~~~~~~~~~~~

MODEL Compiler system - transforms YAML configurations into framework-agnostic WebsiteModel instances. Includes the compilation pipeline, resolution engine, validators, and diff tools.

cli
~~~

Command-line interface for MODEL inspection and analysis. Provides tools for querying, inspecting, and comparing compiled MODELs.

config_models
~~~~~~~~~~~~~

Pydantic v2 models for validating YAML configuration files. These models ensure type safety and data integrity for all website configurations.

mcp_server
~~~~~~~~~~

Model Context Protocol (MCP) server implementation for AI-assisted configuration generation and validation.

exceptions
~~~~~~~~~~

Custom exception hierarchy for error handling throughout the ASTROFORGE framework.

Module Overview
---------------

For detailed documentation of each module, see the individual module pages listed in the table of contents above.
