# MODEL Compiler & Inspector - Quick Start Guide

**Last Updated:** 2026-02-11
**Phase:** D.5 - Frontend Integration

---

## Quick Access

### Start Dashboard
```bash
cd /Users/kovachevich/DEV-25/ASTROFORGE-V2
poetry run python -m editor.backend.main
```

### URLs
- **MODEL Compiler:** http://localhost:8000/model-compiler
- **MODEL Inspector:** http://localhost:8000/model-inspector
- **Dashboard Home:** http://localhost:8000/

---

## MODEL Compiler - 60 Second Guide

### What It Does
Compiles YAML configuration files into a single framework-agnostic MODEL file.

### How to Use

1. **Open Compiler**
   - Navigate to http://localhost:8000/model-compiler

2. **Select Project**
   - Choose from dropdown (e.g., "tejl-agency")

3. **Choose Format**
   - MessagePack (binary, compact) - recommended
   - JSON (text, human-readable) - for debugging

4. **Click Compile**
   - Watch progress bar fill to 100%
   - Wait 10-30 seconds depending on project size

5. **View Results**
   - Check validation stats (errors/warnings/info)
   - Download MODEL file
   - Download validation report (JSON)
   - Or click "Open in Inspector"

**That's it!** You've compiled a MODEL.

---

## MODEL Inspector - 60 Second Guide

### What It Does
Browse and inspect the structure of compiled MODEL files.

### How to Use

#### Option A: From Compiler
1. After compilation, click "🔍 Open in Inspector"
2. MODEL loads automatically

#### Option B: Upload File
1. Open http://localhost:8000/model-inspector
2. Click "📤 Upload MODEL" or drag & drop a .msgpack/.json file
3. MODEL loads automatically

### Browsing Pages
1. **Select Page:** Click any page in left sidebar
2. **View Details:** Right panel shows:
   - URLs (canonical + all languages)
   - Sections (with item counts)
   - JSON-LD schema (click Show/Hide)
   - Head tags (click Show/Hide)

### Searching
- Type in search box to filter pages by ID or URL
- Results update in real-time
- Clear search to see all pages

**That's it!** You're inspecting the MODEL.

---

## Common Workflows

### Workflow 1: Compile and Inspect
```
Compiler → Select Project → Compile → Open in Inspector → Browse Pages
Time: ~2 minutes
```

### Workflow 2: Compare Formats
```
Compiler → MessagePack → Download
Compiler → JSON → Download
Inspector → Upload both → Compare structure
Time: ~5 minutes
```

### Workflow 3: Debug Validation Issues
```
Compiler → Compile → See validation errors
Compiler → Download Report → Open in text editor
Fix YAML configs → Compile again → Verify fixed
Time: ~10 minutes
```

---

## Tips & Tricks

### Compiler Tips

**Tip 1:** Use MessagePack for Production
- Smaller file size (30-50% smaller)
- Faster parsing
- Binary format

**Tip 2:** Use JSON for Debugging
- Human-readable
- Easy to inspect with text editor
- Good for troubleshooting

**Tip 3:** Watch Progress Messages
- Shows current step (parsing, resolving, compiling)
- Helps identify slow steps
- Good for large projects

### Inspector Tips

**Tip 4:** Search by URL
- Find pages by their URL path
- Example: search "about" finds `/about`, `/about-us`, etc.

**Tip 5:** Check JSON-LD First
- Verifies structured data is correct
- Important for SEO
- Should match page type (WebPage, BlogPosting, etc.)

**Tip 6:** Count Sections
- Quick way to verify page completeness
- Each section should have content
- Missing sections = incomplete page

---

## Keyboard Shortcuts

Currently none implemented. Future enhancement opportunity.

---

## Troubleshooting

### Problem: Dropdown is Empty

**Cause:** No projects found in config/ directory

**Solution:**
```bash
ls config/
# Should show at least one project folder
# Each folder must have site_config.yaml
```

### Problem: Compilation Fails Immediately

**Cause:** Invalid config directory or permissions

**Solution:**
1. Check backend logs for detailed error
2. Verify project folder exists
3. Check file permissions

### Problem: Progress Bar Stuck

**Cause:** Backend compilation hung or network issue

**Solution:**
1. Refresh browser page
2. Check backend is still running
3. Restart backend server if needed

### Problem: Inspector Won't Load File

**Cause:** Invalid MODEL format or parse error

**Solution:**
1. Check file is .msgpack or .json
2. Try the other format (MessagePack ↔ JSON)
3. Check browser console for error details

### Problem: Search Not Working

**Cause:** MODEL not loaded or JavaScript error

**Solution:**
1. Ensure MODEL is loaded (page count > 0)
2. Check browser console for errors
3. Try refreshing page

---

## Feature Comparison

| Feature | Compiler | Inspector |
|---------|----------|-----------|
| Compile YAML → MODEL | ✅ | ❌ |
| Real-time progress | ✅ | ❌ |
| Download MODEL | ✅ | ❌ |
| Upload MODEL | ❌ | ✅ |
| Browse pages | ❌ | ✅ |
| View page details | ❌ | ✅ |
| Search pages | ❌ | ✅ |
| View JSON-LD | ❌ | ✅ |
| View head tags | ❌ | ✅ |

**Use Compiler for:** Creating MODELs
**Use Inspector for:** Exploring MODELs

---

## What's Next?

After mastering the basics, explore:

1. **Incremental Compilation**
   - Check "Incremental" for faster recompilation
   - Only reprocesses changed files
   - Good for iterative development

2. **Validation Reports**
   - Download as JSON
   - Contains detailed issue descriptions
   - Includes file locations and line numbers

3. **Multiple Formats**
   - Compile same project as both MessagePack and JSON
   - Compare file sizes
   - Verify structure is identical

4. **Large Projects**
   - Test with 100+ page projects
   - Monitor compilation time
   - Check Inspector performance

---

## Getting Help

### Documentation
- **Full Spec:** WO-027-phase-d5.2-dashboard-ui.md
- **Testing Guide:** WO-027-TESTING-GUIDE.md
- **Implementation:** WO-027-IMPLEMENTATION-SUMMARY.md

### Support
- Check browser console for errors
- Review backend logs for server-side issues
- Search KNOWLEDGE/GOTCHAS.md for known issues

---

## Limits & Constraints

### Current Version (MVP)

**What Works:**
- ✅ Compile any project in config/
- ✅ Both MessagePack and JSON formats
- ✅ Real-time progress updates
- ✅ Browse compiled MODELs
- ✅ Search and filter pages
- ✅ View all page details

**What Doesn't Work Yet:**
- ❌ Mobile/tablet support (desktop only)
- ❌ Compilation history (no past jobs)
- ❌ Resume interrupted compilation
- ❌ Edit MODEL in Inspector
- ❌ Compare two MODELs
- ❌ Export page details

**File Size Limits:**
- Maximum MODEL size: ~100 MB (browser memory limit)
- Maximum pages: ~1000 pages (performance degrades after)
- Maximum file upload: Limited by browser (typically 500 MB)

**Browser Support:**
- Chrome 90+ ✅
- Firefox 90+ ✅
- Safari 14+ ✅
- Edge 120+ (expected)
- IE11 ❌ (not supported)

---

## FAQ

**Q: Can I compile multiple projects at once?**
A: No, only one compilation at a time currently.

**Q: Can I pause and resume compilation?**
A: No, compilation must complete or be restarted.

**Q: Can I edit the MODEL in Inspector?**
A: No, Inspector is read-only. Edit YAML files and recompile.

**Q: Can I compare two MODELs?**
A: Not yet. Future feature. Workaround: download both as JSON and use a diff tool.

**Q: What if compilation takes too long?**
A: Large projects (500+ pages) may take 1-2 minutes. This is normal.

**Q: Can I use this in production?**
A: Yes, but Dashboard is intended for development/testing. For production deployment, use the CLI compiler directly.

**Q: Does this work offline?**
A: Mostly yes, except MessagePack requires CDN (uses msgpack-lite). Use JSON format for full offline support.

---

## Version History

**v1.0 (2026-02-11)** - Initial Release
- MODEL Compiler UI
- MODEL Inspector UI
- MessagePack and JSON support
- Real-time progress updates
- Search and filter
- Full page detail views

**Future Versions:**
- v1.1 - Compilation history
- v1.2 - Mobile/tablet support
- v1.3 - MODEL comparison view
- v2.0 - Live editing

---

**Quick Start Version:** 1.0
**Last Updated:** 2026-02-11 18:45
