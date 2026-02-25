# ASTROFORGE MCP Server

Model Context Protocol server that exposes ASTROFORGE Pydantic models to Claude Code for AI-powered config creation.

## Quick Start

### 1. Configure Claude Code

The MCP server is automatically configured when you run:

```bash
poetry run python scripts/configure_mcp.py
```

This adds the `astroforge-config` server to your `~/.claude.json`.

### 2. Restart Claude Code

After configuration, restart Claude Code to activate the MCP server.

### 3. Verify Connection

In Claude Code, you should now be able to:

- Query available models: `List all ASTROFORGE models`
- Get model schemas: `Show me the schema for SiteConfigModel`
- Validate configs: `Validate this YAML against HeroSectionContentModel`

## Manual Testing

Test the server directly:

```bash
# Test model registry
poetry run python -c "
from src_py.mcp_server.model_registry import registry
print('Available models:', len(registry.list_models()))
print('Models:', registry.list_models()[:5])
"

# Test schema retrieval
poetry run python -c "
from src_py.mcp_server.model_registry import registry
schema = registry.get_model_schema('SiteConfigModel')
print('Required fields:', schema.get('required', []))
"
```

## Available Resources

### `config://models`

Lists all available Pydantic models.

**Example:**
```
Claude Code: "List all ASTROFORGE models"
→ Returns JSON with 35+ model names
```

### `config://models/{model_name}/schema`

Gets the JSON schema for a specific model.

**Example:**
```
Claude Code: "Show me the schema for SiteConfigModel"
→ Returns complete JSON Schema with field definitions
```

### `config://models/all`

Gets all model schemas at once (for bulk operations).

## Available Tools

### `validate_yaml_config`

Validates YAML content against a Pydantic model.

**Parameters:**
- `yaml_content` (str): YAML to validate
- `model_name` (str, optional): Model to validate against (default: SiteConfigModel)

**Returns:**
- `valid` (bool): Whether validation passed
- `data` (dict): Parsed and validated data (if valid)
- `error` (str): Error message (if invalid)

**Example:**
```
Claude Code: "Validate this config against SiteConfigModel:
project_name: test
site_domain: https://example.com
..."
```

### `get_example_config`

Generates an example config based on a model schema.

**Parameters:**
- `model_name` (str, optional): Model to generate example for (default: SiteConfigModel)

## Architecture

```
src_py/mcp_server/
├── __init__.py           # Package initialization
├── model_registry.py     # Registry of all Pydantic models
├── server.py             # FastMCP server implementation
└── README.md            # This file
```

## Models Exposed

35 Pydantic models including:

**Site Config:**
- `SiteConfigModel` - Main site configuration
- `GlobalNavbarCTAConfig` - Navbar CTA configuration
- `NavLinkItemConfig` - Navigation links
- `SocialProfilesModel` - Social media profiles

**Page Config:**
- `PageConfigFileStructure` - Page structure
- `PageLangContentModel` - Page content per language

**Sections:**
- `HeroSectionContentModel` - Hero sections
- `FeatureGridSectionContentModel` - Feature grids
- `TestimonialSliderSectionContentModel` - Testimonials
- `ContactFormSectionContentModel` - Contact forms
- And 25+ more section types...

**Collections:**
- `CollectionConfigModel` - Collection configuration
- `BlogPostModel` - Blog posts
- `AuthorModel` - Authors

See `src_py/config_models/` for complete model definitions.

## Troubleshooting

### Server not showing in Claude Code

1. Check `~/.claude.json` for `astroforge-config` in `mcpServers`
2. Restart Claude Code completely
3. Check logs in Claude Code settings

### Import errors

Run poetry install:
```bash
poetry install
```

### Model not found

List available models:
```bash
poetry run python -c "from src_py.mcp_server.model_registry import registry; print(registry.list_models())"
```

## Next Steps

- **Phase 3:** Build 2D canvas viewer (`editor/`)
- **Phase 4:** Test end-to-end workflow
- **Phase 5:** Expand with Schema.org catalog (future)
