# ASTROFORGE MCP Config Creator - Testing Guide

Quick reference for testing the MVP implementation.

---

## Prerequisites

✅ MCP server configured (run `poetry run python scripts/configure_mcp.py` if not done)
✅ Claude Code installed and ready
✅ All dependencies installed (`poetry install`)

---

## Test 1: MCP Server Standalone

**Purpose:** Verify MCP server can start and respond to queries.

```bash
# Test model registry
poetry run python -c "
from src_py.mcp_server.model_registry import registry
print('✅ Models loaded:', len(registry.list_models()))
print('✅ Sample models:', registry.list_models()[:5])
"

# Expected output:
# ✅ Models loaded: 35
# ✅ Sample models: ['AstroConfigDefaultsModel', 'AuthorLangContentModel', ...]
```

```bash
# Test schema retrieval
poetry run python -c "
from src_py.mcp_server.model_registry import registry
schema = registry.get_model_schema('SiteConfigModel')
print('✅ Schema type:', schema.get('type'))
print('✅ Required fields:', schema.get('required', []))
"

# Expected output:
# ✅ Schema type: object
# ✅ Required fields: ['project_name', 'site_domain', 'site_name', ...]
```

**Status:** Should show "✅ Models loaded: 35" with no errors.

---

## Test 2: Canvas Backend

**Purpose:** Verify FastAPI backend can serve the UI and process YAML.

```bash
# Test backend imports
cd editor/backend
poetry run python -c "
from main import app
print('✅ Backend loaded')
print('✅ Routes:', [r.path for r in app.routes if not r.path.startswith('/docs')])
"

# Expected output:
# ✅ Backend loaded
# ✅ Routes: ['/openapi.json', '/', '/health', '/api/visualize', '/api/load-tejl']
```

```bash
# Start backend server
cd editor/backend
poetry run python main.py

# Expected output:
# INFO:     Started server process
# INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Test in browser:**
1. Open `http://localhost:8000`
2. Should see "ASTROFORGE Config Canvas" header
3. Click "Load TEJL Example" button
4. Should populate left panel with YAML
5. Click "Visualize Config"
6. Should see colored sections on right panel

**Status:** UI loads, TEJL example displays, sections render with colors.

---

## Test 3: MCP Integration with Claude Code

**Purpose:** Verify Claude Code can query MCP server for schemas.

### Step 1: Verify MCP Configuration

```bash
grep -A 10 "astroforge-config" ~/.claude.json
```

**Expected output:**
```json
"astroforge-config": {
  "type": "stdio",
  "command": "poetry",
  "args": [
    "run",
    "python",
    "-m",
    "src_py.mcp_server.server"
  ],
  "cwd": "/Users/kovachevich/DEV-25/ASTROFORGE-V2"
}
```

### Step 2: Restart Claude Code

**IMPORTANT:** Claude Code must be fully restarted to load MCP servers.

1. Quit Claude Code completely
2. Reopen Claude Code
3. Open ASTROFORGE-V2 project

### Step 3: Test MCP Queries

**Query 1: List Models**
```
You: "List all available ASTROFORGE models"

Expected: Claude queries config://models and returns list of 35 models
```

**Query 2: Get Schema**
```
You: "Show me the schema for SiteConfigModel"

Expected: Claude queries config://models/SiteConfigModel/schema and returns JSON schema
```

**Query 3: Explain Model**
```
You: "What fields does HeroSectionContentModel have?"

Expected: Claude queries schema and explains fields like headline, subheadline, buttons, image_src
```

**Status:** Claude should respond with actual schema data, not generic answers.

---

## Test 4: End-to-End Config Generation

**Purpose:** Complete workflow from prompt to visualization.

### Step 1: Generate Config

In Claude Code:
```
You: "Create a basic site_config.yaml for a tech agency website called 'Quantum Tech'
with English and German languages, focusing on AI and machine learning services."
```

**Expected:**
- Claude queries `config://models/SiteConfigModel/schema`
- Claude generates valid YAML matching schema
- YAML includes all required fields:
  - `project_name`
  - `site_domain`
  - `site_name`
  - `author`
  - `languages` (en, de)
  - `global_nav_links`
  - `astro_config_defaults`

### Step 2: Validate Config

```
You: "Validate this config"
```

**Expected:**
- Claude uses `validate_yaml_config` tool
- Returns `{"valid": true}` or error details

### Step 3: Visualize in Canvas

1. Copy generated YAML from Claude Code
2. Open `http://localhost:8000` (canvas backend must be running)
3. Paste YAML into left panel
4. Click "Visualize Config"

**Expected:**
- 🔵 PROJECT METADATA section shows project info
- 🟣 LANGUAGES section shows en, de
- 🟢 NAVIGATION section shows nav links
- All sections display correctly with field values

**Status:** Full workflow completes without errors.

---

## Test 5: TEJL Reference Config

**Purpose:** Verify canvas works with real-world config.

1. Start canvas: `cd editor/backend && poetry run python main.py`
2. Open `http://localhost:8000`
3. Click **"Load TEJL Example"** button
4. Click **"Visualize Config"**

**Expected sections:**
- ✅ PROJECT METADATA (blue)
  - project_name: "tejl_agency"
  - site_domain: "https://www.tejl.hr"
  - site_name: "TEJL Digital"
- ✅ LANGUAGES (purple)
  - languages: en, de
  - default_language: en
- ✅ NAVIGATION (green)
  - global_nav_links with multiple languages
- ✅ SOCIAL PROFILES (red)
  - LinkedIn, Twitter, etc.
- ✅ SEO & SCHEMA.ORG (orange)
  - meta_description, canonical_domain
- ✅ ASTRO CONFIG (gray)
  - base, site, integrations

**Status:** All 6 sections render with correct data.

---

## Troubleshooting

### MCP Server Not Found in Claude Code

**Symptoms:** Claude doesn't recognize MCP queries or says server not available.

**Solutions:**
1. Verify configuration:
   ```bash
   grep "astroforge-config" ~/.claude.json
   ```
2. Reconfigure if missing:
   ```bash
   poetry run python scripts/configure_mcp.py
   ```
3. **Restart Claude Code completely** (quit and reopen)

### Canvas Backend Won't Start

**Symptoms:** `poetry run python main.py` fails with import errors.

**Solutions:**
1. Check dependencies:
   ```bash
   poetry install
   ```
2. Verify FastAPI installed:
   ```bash
   poetry show fastapi uvicorn
   ```
3. Check port 8000 not in use:
   ```bash
   lsof -ti:8000
   # If process found, kill it:
   lsof -ti:8000 | xargs kill -9
   ```

### Canvas Shows No Sections

**Symptoms:** Visualize button works but no sections appear.

**Solutions:**
1. Check browser console for errors (F12)
2. Verify YAML is valid:
   ```bash
   poetry run python -c "
   import yaml
   with open('config/tejl-agency/site_config.yaml') as f:
       config = yaml.safe_load(f)
       print('✅ YAML valid:', type(config))
   "
   ```
3. Check backend logs for errors

### Claude Generates Invalid YAML

**Symptoms:** Validation tool reports errors.

**Solutions:**
1. Ask Claude to use the validation tool:
   ```
   You: "Validate this YAML against SiteConfigModel"
   ```
2. Check what fields are missing:
   ```
   You: "What are the required fields for SiteConfigModel?"
   ```
3. Regenerate with explicit requirements:
   ```
   You: "Create a SiteConfigModel YAML with all required fields"
   ```

---

## Success Checklist

Before considering MVP complete, verify:

- [ ] ✅ MCP server loads 35 models without errors
- [ ] ✅ Canvas backend starts on port 8000
- [ ] ✅ Canvas UI loads in browser
- [ ] ✅ TEJL example loads and visualizes
- [ ] ✅ MCP configured in `~/.claude.json`
- [ ] ✅ Claude Code recognizes MCP server (after restart)
- [ ] ✅ Claude can query model schemas
- [ ] ✅ Claude can generate valid YAML configs
- [ ] ✅ Canvas displays generated configs correctly

---

## Quick Command Reference

```bash
# Configure MCP (one-time)
poetry run python scripts/configure_mcp.py

# Start Canvas Backend
cd editor/backend && poetry run python main.py

# Test MCP Server
poetry run python -c "from src_py.mcp_server.model_registry import registry; print(len(registry.list_models()))"

# Test Canvas Backend
cd editor/backend && poetry run python -c "from main import app; print([r.path for r in app.routes])"

# Load TEJL Config
curl http://localhost:8000/api/load-tejl | jq .

# Health Check
curl http://localhost:8000/health
```

---

## Next Steps After MVP Validation

Once all tests pass:

1. **Document findings** in MCP-MVP-STATUS.md
2. **Phase 5: Expand canvas** to handle page and collection configs
3. **Phase 6: Add Schema.org catalog** to MCP resources
4. **Phase 7: Framework abstraction** (original plan)

---

*For detailed implementation status, see [MCP-MVP-STATUS.md](MCP-MVP-STATUS.md)*
