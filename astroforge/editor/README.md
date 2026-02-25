# ASTROFORGE Visual Editor

AI-powered visual site builder with 2D graph visualization.

## Quick Start

```bash
# Start backend
cd editor/backend
poetry run uvicorn main:app --host 0.0.0.0 --port 7420 --reload

# Open in browser
http://localhost:7420              # Main UI: Site Builder
http://localhost:7420/config-canvas  # Testing tool
```

## Two UIs

### 1. Site Builder (Main UI)
**URL:** http://localhost:7420/

**Purpose:** Generate complete websites with AI visualization

**Features:**
- Describe entire website in natural language
- AI generates site_config.yaml + page configs
- 2D graph visualization showing:
  - Config node (center, blue)
  - Page nodes (radial, green)
  - Connection lines showing hierarchy
- Real-time progress log
- Interactive nodes (click for details)
- 3 strictness levels (basic, standard, complete)

**Example prompt:**
```
Croatian bakery website called 'Sweet Dreams' in Zagreb.
Two languages (Croatian and English).
Include home page, about us, products page with categories, contact page.
Modern design, warm colors.
```

### 2. Config Canvas (Testing Tool)
**URL:** http://localhost:7420/config-canvas

**Purpose:** Test config generation in isolation

**Features:**
- Generate just site_config.yaml
- Visualize config sections as colored blocks
- Test strictness levels
- Quick validation testing
- Load TEJL example config

---

## API Endpoints

### Generate Entire Site
```bash
POST /api/generate-site
{
  "prompt": "Describe your website...",
  "strictness": 2,  # 1=basic, 2=standard, 3=complete
  "is_demo": true
}

Response:
{
  "site": {
    "config": {...},              # Full site_config.yaml
    "components": [
      {"type": "config", "id": "site_config", "name": "...", ...},
      {"type": "page", "id": "home", "name": "Home", "path": "/", ...},
      {"type": "page", "id": "about", "name": "About", "path": "/about", ...},
      ...
    ],
    "metadata": {...}
  }
}
```

### Generate Config Only
```bash
POST /api/generate-config
{
  "prompt": "Describe your website...",
  "strictness": 2,
  "is_demo": true
}

Response:
{
  "yaml_content": "project_name: ...\nsite_domain: ..."
}
```

### Check AI Status
```bash
GET /ai-status

Response:
{
  "ready": true,
  "status": "online"
}
```

---

## Architecture

```
editor/
├── backend/
│   ├── main.py           # FastAPI server (two UIs + APIs)
│   └── claude_daemon.py  # Headless Claude executor
└── frontend/
    ├── site-builder.html     # Main UI
    ├── site-builder.js       # Graph visualization
    ├── config-canvas.html    # Testing tool
    ├── app.js                # Config visualization
    └── styles.css            # Shared styles
```

---

## How Site Builder Works

### Generation Flow

1. **User Input**
   - User describes website in natural language
   - Selects strictness level (1-3)
   - Clicks "Generate Site"

2. **AI Processing**
   - Backend spawns headless Claude Code (`claude -p`)
   - Claude queries MCP server for schemas/docs
   - Claude generates site_config.yaml
   - Backend validates against SiteConfigModel
   - Backend extracts pages from navigation
   - Returns structured site data

3. **Visualization**
   - Frontend renders 2D graph
   - Config node at center (blue)
   - Page nodes radially positioned (green)
   - Lines show relationships
   - Interactive: click nodes for details

### Graph Layout

```
        [Page]
           |
   [Page]--[Config]--[Page]
           |
        [Page]
```

**Center:** Site Config (blue)
**Inner ring:** Pages from navigation (green)
**Lines:** Config → Page connections

---

## Strictness Levels

| Level | Name | Schema.org Fields | Use Case |
|-------|------|------------------|----------|
| 1 | Basic | type, name, description | Quick prototypes |
| 2 | Standard | + address, contact, social | Most websites |
| 3 | Complete | + geo, hours, ratings, all type-specific | Maximum SEO |

**Documentation:** `PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/STRICTNESS-LEVELS.md`

---

## Testing

### Test Site Generation
```bash
curl -X POST http://localhost:7420/api/generate-site \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Bakery website called Sweet Dreams in Zagreb. Croatian and English. Pages: home, about, products, contact.",
    "strictness": 2,
    "is_demo": true
  }' | python3 -m json.tool
```

Expected output:
- 1 config component
- 4 page components (home, about, products, contact)
- Languages: hr, en
- All components properly structured

### Test Config Only
```bash
curl -X POST http://localhost:7420/api/generate-config \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Bakery in Zagreb called Sweet Dreams",
    "strictness": 2,
    "is_demo": true
  }'
```

---

## Current Capabilities

✅ **Working:**
- Generate site_config.yaml with AI
- Extract pages from navigation
- Visualize site structure as 2D graph
- Support 3 strictness levels
- Pure YAML output (no Python objects)
- MCP integration for schemas/docs
- Real-time progress logging
- Interactive graph nodes

❌ **Not Yet:**
- Generate page content (sections)
- Stream generation progress
- Edit components visually
- Persist generated sites
- Export to files
- Deploy functionality

---

## Visualization Details

### Node Types

| Type | Color | Position | Info Shown |
|------|-------|----------|------------|
| Config | Blue (#667eea) | Center | Site name, language count |
| Page | Green (#48bb78) | Radial | Page name, path |
| Collection | Orange (#ed8936) | Outer ring | Collection name, item count |

### Node Interactions

- **Hover:** Lift effect + shadow
- **Click:** Show component details (future: edit modal)
- **Lines:** Show parent-child relationships

---

## Development Notes

### File Organization
- **site-builder.***: Main UI for full site generation
- **config-canvas.***: Legacy testing tool (config only)
- **main.py**: Routes both UIs + API endpoints
- **claude_daemon.py**: Headless Claude executor

### Sync Protocol
All changes follow `PROJECT-INTERNAL/GOVERNANCE/SYNC-PROTOCOL.md`:
- Update code → update docs → update MCP → test via UI
- Never test through conversation - always via UI

### State Management
- Frontend state: `currentSite` object
- No persistence (yet) - regenerate each time
- Future: localStorage, backend storage

---

## Troubleshooting

### Port 8000 already in use
```bash
# Find and kill process
lsof -ti:7420 | xargs kill -9

# Or use different port
uvicorn main:app --port 8001
```

### Backend not reloading
```bash
# Check logs
tail -f /tmp/canvas_backend.log

# Restart manually
pkill -f "uvicorn main:app"
cd editor/backend && poetry run uvicorn main:app --reload
```

### AI not generating
1. Check AI status indicator (top right)
   - Green ✓ = ready
   - Orange spinner = loading
   - Red × = offline
2. Check backend logs: `/tmp/canvas_backend.log`
3. Verify MCP server working:
   ```bash
   poetry run python -c "from src_py.mcp_server.model_registry import registry; print(len(registry.list_models()))"
   # Should output: 35
   ```

### Visualization not showing
1. Open browser console (F12)
2. Check for JavaScript errors
3. Verify API response structure:
   ```bash
   curl http://localhost:7420/api/generate-site -X POST ...
   # Should return {"site": {"components": [...]}}
   ```

---

## Future Enhancements

### Phase 2: Page Content Generation
- Generate page section configs
- Visualize sections as sub-nodes
- Click page → expand to show sections
- Generate content for each section

### Phase 3: Real-Time Streaming
- Stream generation progress
- Show components as they're created
- Animate node appearance
- Live log updates

### Phase 4: Interactive Editing
- Click node → edit modal
- Drag nodes to rearrange
- Add/remove components visually
- Save changes back to config

### Phase 5: Export & Deploy
- Download generated configs as ZIP
- Generate Astro site directly
- Deploy to hosting (Vercel, Netlify)

---

**Status:** MVP Complete - Site structure visualization working ✅

**Next:** Page content generation (sections within pages)
