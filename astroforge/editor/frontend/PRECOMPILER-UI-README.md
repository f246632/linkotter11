# Precompiler Dashboard UI

Interactive interface for reviewing and resolving configuration issues detected by the ASTROFORGE precompiler.

## Overview

The Precompiler UI provides a visual, interactive way to:
- **Analyze** project configurations for issues
- **Review** detected problems with severity levels and categories
- **Accept** automatic fixes with one click
- **Forward** complex issues to AI for guidance
- **Ignore** intentional configuration choices

## Features

### 1. Results Summary Dashboard
- Shows total issues by severity (ERROR, WARNING, SUGGESTION)
- Breakdown by category (References, Interlinks, SEO, Translations, etc.)
- Color-coded badges for quick status assessment

### 2. Advanced Filtering
- Filter by severity level (Errors, Warnings, Suggestions)
- Filter by category (References, SEO, Navigation, etc.)
- Real-time filtering without re-analysis

### 3. Issue Cards
- Expandable cards for each issue
- Displays:
  - Severity badge (color-coded)
  - Category badge
  - Rule ID
  - Affected file path
  - Issue description
  - Proposed fix details (if available)

### 4. Unified Diff Viewer
- Shows exactly what will change
- Color-coded diff display:
  - Green: additions
  - Red: deletions
  - Blue: context lines
- Monospace font for code clarity

### 5. Three-Button Action System

#### ✓ Accept Fix (Green)
- Applies the automatic correction
- Creates backup before modification
- Re-validates after application
- Removes resolved issue from list
- Safety levels:
  - **Safe**: Auto-apply with confidence
  - **Review**: Show diff, user confirms
  - **Dangerous**: Explicit confirmation required

#### 🤖 Forward to AI (Blue)
- Generates contextual AI prompt
- Includes issue details and proposed fix
- Copies prompt to clipboard
- Shows prompt in modal for review
- User pastes into AI chat for guidance

#### ⊗ Ignore (Gray)
- Marks issue as intentional
- Prompts for reason (documentation)
- Persists to `.astroforge/ignored-issues.json`
- Won't show in future analyses
- Can be manually removed if needed

## Architecture

```
┌─────────────────────────────────────────────────────┐
│             Precompiler Dashboard UI                │
│              (precompiler-ui.html)                  │
└─────────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│          JavaScript State Management                 │
│             (precompiler.js)                        │
│  • Fetch issues from API                            │
│  • Apply filters                                     │
│  • Handle user actions                              │
│  • Update UI reactively                             │
└─────────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│            FastAPI Backend Routes                    │
│      (editor/backend/routes/precompiler.py)         │
│  • POST /api/precompiler/analyze                    │
│  • POST /api/precompiler/accept-fix                 │
│  • POST /api/precompiler/ignore                     │
│  • POST /api/precompiler/forward-ai                 │
└─────────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│          Precompiler Service Layer                   │
│   (editor/backend/services/precompiler_service.py)  │
│  • Coordinate detection + correction                │
│  • Handle file operations safely                    │
│  • Manage ignored issues                            │
└─────────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│   Detection Engine + Correction Engine              │
│   (src_py/precompiler/)                             │
│  • Scan configs for issues                          │
│  • Generate corrections                             │
│  • Validate fixes                                   │
└─────────────────────────────────────────────────────┘
```

## Usage

### Starting the Dashboard

1. **Start the backend:**
   ```bash
   cd editor/backend
   poetry run uvicorn main:app --reload
   ```

2. **Open the UI:**
   - Navigate to: `http://localhost:7420/precompiler`
   - Or use the main dashboard and navigate to Precompiler section

### Workflow

1. **Select Project**
   - Choose from dropdown (automatically populated from `config/` directory)

2. **Analyze Configs**
   - Click "🔍 Analyze Configs"
   - Wait for analysis (typically 1-3 seconds)

3. **Review Issues**
   - Summary shows total counts by severity and category
   - Click any issue card to expand details

4. **Take Action**
   - **Accept Fix**: Apply automatic correction
   - **Forward to AI**: Get contextual guidance
   - **Ignore**: Mark as intentional

5. **Re-analyze**
   - After accepting fixes, re-analyze to see if issues are resolved
   - New issues may appear (e.g., if fix creates new files that need content)

## API Endpoints

### POST `/api/precompiler/analyze`

Analyze project for configuration issues.

**Request:**
```json
{
  "project_id": "tejl-agency"
}
```

**Response:**
```json
{
  "success": true,
  "project_id": "tejl-agency",
  "total_issues": 5,
  "issues": [
    {
      "severity": "ERROR",
      "category": "References",
      "rule_id": "REF002",
      "message": "Referenced author 'john-doe' does not exist",
      "affected_file": "pages/blog-colllection/my-post.yaml",
      "field_path": "author",
      "has_correction": true,
      "correction_preview": "Create missing author page 'john-doe'",
      "correction_diff": "--- /dev/null\n+++ pages/authors-colllection/john-doe.yaml\n...",
      "correction_safety": "safe",
      "correction_action": "create_file",
      "correction_target_file": "pages/authors-colllection/john-doe.yaml"
    }
  ],
  "summary": {
    "by_severity": {
      "ERROR": 2,
      "WARNING": 3
    },
    "by_category": {
      "References": 2,
      "SEO": 3
    }
  }
}
```

### POST `/api/precompiler/accept-fix`

Apply a proposed correction.

**Request:**
```json
{
  "project_id": "tejl-agency",
  "rule_id": "REF002",
  "affected_file": "pages/blog-colllection/my-post.yaml",
  "correction_target_file": "pages/authors-colllection/john-doe.yaml",
  "correction_action": "create_file",
  "correction_content": "page_id: john-doe\ntitle:\n  en: John Doe"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully created pages/authors-colllection/john-doe.yaml",
  "applied_file": "pages/authors-colllection/john-doe.yaml",
  "backup_path": null
}
```

### POST `/api/precompiler/ignore`

Mark an issue as ignored.

**Request:**
```json
{
  "project_id": "tejl-agency",
  "rule_id": "SEO003",
  "affected_file": "pages/home.yaml",
  "field_path": "meta_description",
  "reason": "Homepage intentionally has no meta description"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Issue SEO003 ignored for pages/home.yaml",
  "ignored_issues_file": ".astroforge/ignored-issues.json"
}
```

### POST `/api/precompiler/forward-ai`

Generate AI prompt for manual resolution.

**Request:**
```json
{
  "project_id": "tejl-agency",
  "rule_id": "REF002",
  "affected_file": "pages/blog-colllection/my-post.yaml",
  "message": "Missing author reference 'john-doe'",
  "field_path": "author",
  "user_context": "This is a guest author, not in our database"
}
```

**Response:**
```json
{
  "success": true,
  "guidance": "Analysis of the issue and recommended approaches...",
  "suggested_actions": [
    "Create author page with minimal info",
    "Remove author reference",
    "Add to external authors list"
  ]
}
```

## File Structure

```
editor/frontend/
├── precompiler-ui.html       # Main HTML (standalone page)
├── precompiler.js            # JavaScript logic (vanilla JS)
└── PRECOMPILER-UI-README.md  # This file

editor/backend/
├── routes/
│   └── precompiler.py        # API routes
├── services/
│   └── precompiler_service.py # Business logic
└── models/
    └── precompiler.py        # Pydantic models

src_py/precompiler/
├── engine.py                 # Detection Rules Engine
└── corrections/
    └── engine.py             # Correction Generator
```

## Design Decisions

### Why Vanilla JavaScript?

- **Consistency**: Existing dashboard uses vanilla JS
- **Simplicity**: No build tooling required
- **Performance**: Fast load times, no bundle overhead
- **Maintainability**: Easy to understand, no framework lock-in

### Why Three-Button System?

The three-button approach provides:

1. **Accept Fix**: Fast path for safe, automatic corrections
2. **Forward to AI**: Escalation for complex issues requiring human judgment
3. **Ignore**: Acknowledgment of intentional choices

This covers all possible user intents without overwhelming with options.

### Safety Levels

Corrections are classified by safety:

- **Safe**: Can be auto-applied confidently (e.g., create missing file from template)
- **Review**: User should review diff before applying (e.g., modify existing content)
- **Dangerous**: Explicit confirmation required (e.g., delete files, major changes)

Visual indicators (button colors) reflect these levels.

## Customization

### Adding New Categories

Categories are auto-detected from the analysis results. No frontend changes needed.

### Styling

All styles are inline in `precompiler-ui.html` for simplicity. Key CSS variables:

- Primary color: `#667eea` (purple gradient)
- Error color: `#c53030` (red)
- Warning color: `#d97706` (orange)
- Info color: `#2b6cb0` (blue)
- Success color: `#10b981` (green)

### Extending Actions

To add a new action button:

1. Add button to `renderActionButtons()` function
2. Add event listener in `renderIssuesList()`
3. Implement handler function (e.g., `handleCustomAction()`)
4. Add backend endpoint if needed

## Troubleshooting

### Issue: No projects in dropdown

**Cause**: No projects in `config/` directory with `site_config.yaml`

**Solution**:
```bash
ls config/
# Ensure at least one project exists
```

### Issue: Analysis fails with 404

**Cause**: Precompiler service not initialized

**Solution**: Check backend logs for initialization errors:
```bash
cd editor/backend
poetry run uvicorn main:app --reload
# Check for "Precompiler service initialized" message
```

### Issue: Accept Fix fails

**Cause**: File permissions or invalid correction data

**Solution**: Check backend logs for detailed error message

### Issue: Styles not loading

**Cause**: Styles are inline in HTML, so this shouldn't happen

**Solution**: Ensure you're accessing via `/precompiler` route, not opening HTML directly

## Performance

- **Analysis time**: Typically 1-3 seconds for projects with 10-50 pages
- **Fix application**: Atomic writes, typically <100ms
- **UI rendering**: Handles 100+ issues without lag
- **Memory usage**: Lightweight, <50MB for typical projects

## Future Enhancements

Potential improvements (not yet implemented):

1. **Batch operations**: Accept all safe fixes with one click
2. **Undo functionality**: Revert recently applied fixes
3. **Issue grouping**: Group related issues (e.g., all missing authors)
4. **Live reloading**: Auto-refresh when config files change
5. **Dark mode**: Toggle between light/dark themes
6. **Export report**: Download issues as JSON/CSV

## Contributing

When adding new features:

1. **Backend changes**: Update `precompiler_service.py` + add tests
2. **API changes**: Update `routes/precompiler.py` + update models
3. **Frontend changes**: Update `precompiler.js` + update this README
4. **Test manually**: Use the UI to verify all workflows work

## License

Part of the ASTROFORGE project. See main project LICENSE file.

---

**Version**: 1.0.0
**Last Updated**: 2026-02-11
**Author**: ASTROFORGE Development Team
