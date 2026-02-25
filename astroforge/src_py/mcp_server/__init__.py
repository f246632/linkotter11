# src_py/mcp_server/__init__.py
"""MCP Server Package - Model Control Protocol for ASTROFORGE.

This package provides a FastMCP (Model Control Protocol) server that exposes all
ASTROFORGE Pydantic models, configuration schemas, and Schema.org type information
to AI assistants and external tools via the MCP protocol.

The MCP server enables AI assistants (like Claude) to:
- Discover all available configuration model schemas
- Generate valid ASTROFORGE configs based on requirements
- Access example configurations for all section types
- Query Schema.org type catalogs and requirements
- Validate YAML configurations before deployment

Architecture Overview
=====================

The MCP server operates in three layers:

1. **Model Discovery Layer**:
   - Discovers all Pydantic models in src_py/config_models/
   - Generates JSON schemas from models
   - Caches schemas in .mcp/ directory for fast access

2. **Resource Layer**:
   - Exposes schemas as MCP resources
   - Provides example configs for all section types
   - Serves Schema.org type information

3. **Tool Layer**:
   - Implements validation tools
   - Provides config generation helpers
   - Enables AI-assisted config creation

Data Synchronization
====================

The server maintains sync with Pydantic models via:

1. **Initial Discovery**: `poetry run just mcp-sync` generates all schemas
2. **Lazy Loading**: Models are discovered on-demand if .mcp/ is missing
3. **Cache Invalidation**: Delete .mcp/ directory to force regeneration
4. **Version Tracking**: Schema versions stored for change detection

MCP Resources Exposed
=====================

The server exposes these MCP resource categories:

1. **Schemas** (JSON Schema format):
   - site-config-schema.json
   - page-config-schema.json
   - section-{type}-schema.json (50+ section types)
   - collection-config-schema.json

2. **Examples** (YAML format):
   - example-site-config.yaml
   - example-page-{type}.yaml (30+ examples)
   - example-section-{type}.yaml (50+ examples)

3. **Catalogs** (JSON format):
   - section-types-catalog.json (all section types)
   - schema-org-types-catalog.json (Schema.org mappings)
   - field-validation-rules.json (all validation rules)

4. **Documentation** (Markdown format):
   - MODEL-README.md (model overview)
   - SCHEMA-ORG-GUIDE.md (structured data guide)
   - CONFIGURATION-GUIDE.md (config creation guide)

Running the MCP Server
======================

Start the server::

    poetry run python -m src_py.mcp_server

The server will:
1. Discover all models in src_py/config_models/
2. Generate JSON schemas if not cached
3. Start listening on configured port (default: 5000)
4. Wait for MCP client connections

Connect with Claude via MCP
===========================

Claude can connect to the MCP server to:

1. **Discover Available Models**:
   "Show me all available section types"
   → Server returns section-types-catalog.json

2. **Generate Example Configs**:
   "Create a blog homepage config"
   → Server provides example-section-blog-listing.yaml

3. **Validate YAML**:
   "Check if this config is valid"
   → Server validates against schemas

4. **Query Requirements**:
   "What fields are required for a product?"
   → Server returns ProductModel schema with required fields

Implementation Details
======================

The server is implemented in server.py using FastMCP framework:

- **Router Setup**: FastMCP router configured with all resources
- **Model Iteration**: Walks src_py/config_models/ discovering models
- **Schema Generation**: Pydantic model_json_schema() used for JSON schemas
- **Example Generation**: Creates realistic examples for all models
- **Caching**: Schemas cached in .mcp/ for performance
- **Error Handling**: Graceful handling of invalid/missing models

Performance Considerations
===========================

- First run: ~2-3 seconds (schema generation)
- Subsequent runs: <100ms (cached schemas)
- Schema caching: ~2MB total for all schemas
- MCP protocol: Efficient JSON-RPC communication
- Model validation: Fast Pydantic validation

Module Structure
================

server.py: Main MCP server implementation
    - FastMCP router setup
    - Model discovery logic
    - Schema and example generation
    - Resource exposure

cache.py: Schema caching layer
    - Cache invalidation logic
    - Version tracking
    - Incremental updates

models_registry.py: Model discovery
    - Dynamic model importing
    - Type hierarchy traversal
    - Docstring extraction

Synchronization Command
=======================

Keep MCP server schemas in sync with code::

    just mcp-sync

This command:
1. Clears existing schema cache
2. Discovers all Pydantic models
3. Generates JSON schemas
4. Creates example configurations
5. Updates documentation catalogs

Best Practices
==============

1. **Keep MCP in Sync**: Run `just mcp-sync` after model changes
2. **Monitor Cache**: Delete .mcp/ if schemas become stale
3. **Test Validation**: Test generated configs with `just validate`
4. **Update Examples**: Add new examples when adding model fields
5. **Document Schemas**: Keep model docstrings up-to-date

Troubleshooting
===============

MCP Server Won't Start:
    - Check port availability: `lsof -i :5000`
    - Verify Python path: `which python3`
    - Check Poetry environment: `poetry env info`

Invalid Schemas Generated:
    - Run `just mcp-sync` to regenerate
    - Check model docstrings for syntax errors
    - Verify Pydantic model definitions

Claude Can't Connect:
    - Verify MCP server is running
    - Check firewall rules
    - Ensure correct host/port configuration
    - Check Claude MCP settings

Module Exports
==============

Primary exports for running the server:

- main: Entry point function to run MCP server
- mcp: FastMCP server instance with all resources configured

Usage Examples
==============

Starting the server from code::

    from src_py.mcp_server import main
    main()

Accessing the server instance directly::

    from src_py.mcp_server import mcp
    # mcp.resources, mcp.tools, mcp.prompts available

See Also
========

- PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ - Config creation guide
- src_py/config_models/ - Pydantic model definitions
- templates_astro/src/components/sections/ - Component implementations
- .mcp/ directory - Generated schemas and examples (auto-created)
- https://spec.modelcontextprotocol.io - MCP protocol specification
"""

from .server import main, mcp

# Phase E: AI Introspection & Query modules (created in WO-035 / WO-036).
# Exported here so callers can do:
#   from src_py.mcp_server import QueryEngine, RelationshipMapper
# The try/except keeps the package importable before those modules are deployed.
try:
    from .query_engine import QueryEngine
    from .relationship_mapper import RelationshipMapper

    __all__ = ["main", "mcp", "QueryEngine", "RelationshipMapper"]
except ImportError:
    __all__ = ["main", "mcp"]

__version__ = "0.1.0"
