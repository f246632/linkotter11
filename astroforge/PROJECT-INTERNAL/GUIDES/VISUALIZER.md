# ASTROFORGE Visualizer

The ASTROFORGE Visualizer is an interactive 3D tool for exploring and previewing your generated static site's page hierarchy.

## Overview

The visualizer provides:

- **3D Force-Directed Graph**: Visual representation of all pages as nodes organized by URL depth
- **Embedded Browser Preview**: View any page in desktop or mobile viewport directly in the sidebar
- **Bidirectional Navigation**: Click nodes to load pages, or navigate in the browser to highlight corresponding nodes
- **Real-time Page Inspection**: See page metadata, depth, type, and collection information

## Running the Visualizer

```bash
# Start the visualizer for a project
python3 -m src_py.visualizer.main <project-name>

# Example
python3 -m src_py.visualizer.main fitness-coach
```

The visualizer will start a local server and open your browser to the visualization interface.

## Server Architecture

The visualizer server uses a specific URL routing architecture:

| Path | Purpose |
|------|---------|
| `/__viz__/` | Visualizer UI (3D graph interface) |
| `/__viz__/api/graph` | JSON API - graph data (nodes, links, metadata) |
| `/__viz__/api/info` | JSON API - project information |
| `/` and all other paths | Output directory (generated site files) |

This architecture allows the embedded iframe to load pages directly without URL prefixes, so navigation within the preview works naturally.

## Features

### 3D Page Hierarchy

Pages are displayed as nodes in a 3D force-directed graph:

- **Depth 0** (Red): Homepage `/`
- **Depth 1** (Teal): Top-level pages `/about/`, `/blog/`, etc.
- **Depth 2** (Purple): Sub-pages `/blog/training/`, `/author/john/`
- **Depth 3+** (Pink): Deep pages `/blog/training/my-post/`

Nodes are connected by hierarchy links showing parent-child relationships.

### Viewport Modes

The sidebar browser preview supports two viewport modes:

- **Desktop** (1440 x 900): Full desktop layout, scaled to fit the sidebar
- **Mobile** (375 x 812): iPhone-sized viewport with rounded corners

The iframe renders at the actual viewport dimensions so responsive CSS works correctly, then CSS transform scales the view to fit the sidebar.

### Bidirectional Sync

- **Click a node** → Page loads in the sidebar browser, camera focuses on the node
- **Navigate in browser** → Corresponding node highlights in the 3D graph

### Controls

- **Desktop/Mobile buttons**: Switch viewport mode
- **Close button**: Close the sidebar (also: press Escape)
- **Reset View**: Return camera to default position
- **Labels**: Toggle node labels on/off

## Code Structure

```
src_py/visualizer/
├── __init__.py
├── main.py              # CLI entry point
├── server.py            # HTTP server with routing
├── data_extractor.py    # Extracts graph data from configs
└── static/
    └── index.html       # Visualizer frontend (3D graph + sidebar)
```

### Key Components

#### `data_extractor.py`

Extracts page hierarchy from project configuration:

- **ADR-004 Compliant**: Dynamically discovers ALL collections without hardcoded names
- Creates nodes for: static pages, collection listings, collection items, category pages, tag pages
- Builds hierarchy links based on URL structure

```python
from src_py.visualizer.data_extractor import extract_graph_from_project

graph = extract_graph_from_project("config/fitness-coach")
print(f"Nodes: {len(graph.nodes)}, Links: {len(graph.links)}")
```

#### `server.py`

HTTP server with three routing zones:

1. **Visualizer UI** (`/__viz__/*`): Serves the visualization interface
2. **API endpoints**: Returns graph data as JSON
3. **Output files**: Serves the generated site for iframe preview

#### `static/index.html`

Single-file frontend using:

- **3d-force-graph**: 3D visualization library
- **THREE.js**: 3D rendering
- Custom CSS for sidebar, controls, and viewport scaling

## Graph Data Structure

The graph API (`/__viz__/api/graph`) returns:

```json
{
  "nodes": [
    {
      "id": "page_home",
      "label": "Homepage Title",
      "type": "page",
      "url": "/",
      "depth": 0,
      "size": 3.0,
      "metadata": {
        "page_id": "home",
        "page_type": "static",
        "full_title": "Full Page Title",
        "collection": null
      }
    }
  ],
  "links": [
    {
      "source": "page_home",
      "target": "page_about",
      "type": "hierarchy",
      "label": "contains"
    }
  ],
  "metadata": {
    "project_name": "my_project",
    "site_name": "My Site",
    "collections": ["blog", "authors"],
    "total_pages": 27,
    "max_depth": 3
  }
}
```

## Exporting Graph Data

You can export the graph data as a JSON file:

```bash
python3 -m src_py.visualizer.main fitness-coach --export graph.json
```

Or programmatically:

```python
from src_py.visualizer.server import export_graph_json

export_graph_json("fitness-coach", "output/graph.json")
```

## Future Enhancements

The visualizer is under active development. Planned features include:

- Page statistics and SEO metrics in the stats panel
- Link relationship visualization (internal links, not just hierarchy)
- Search/filter nodes by type, collection, or keyword
- Export visualization as image
- Multilingual page switching
- Structured data preview

## Troubleshooting

### Port Already in Use

```bash
# Kill existing process on port 8765
lsof -ti :8765 | xargs kill -9
```

### Pages Show Mobile Layout in Desktop Mode

The iframe must render at full viewport dimensions for responsive CSS to work. If you see mobile layout in desktop mode, check that the viewport wrapper has explicit pixel dimensions set.

### 404 Errors on Navigation

Ensure the server is routing non-visualizer paths to the output directory. Check that `output/<project>/` exists and contains `index.html`.
