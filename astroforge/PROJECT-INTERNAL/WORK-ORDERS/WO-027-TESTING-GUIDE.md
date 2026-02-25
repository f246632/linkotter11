# WO-027 Testing Guide: MODEL Compiler & Inspector UI

**Date:** 2026-02-11
**Status:** Implementation Complete - Manual Testing Required

---

## Quick Start

### 1. Start the Dashboard

```bash
cd /Users/kovachevich/DEV-25/ASTROFORGE-V2
poetry run python -m editor.backend.main
```

The server will start on `http://localhost:8000`

### 2. Access URLs

- **Home/Site Builder:** http://localhost:8000/
- **MODEL Compiler:** http://localhost:8000/model-compiler
- **MODEL Inspector:** http://localhost:8000/model-inspector
- **Precompiler:** http://localhost:8000/precompiler

---

## Test Plan

### Test 1: Navigation

**Goal:** Verify all navigation links work

1. Open http://localhost:8000/
2. Click "🔧 MODEL Compiler" link
3. Verify MODEL Compiler page loads
4. Click "🏠 Home" to return
5. Click "🔍 MODEL Inspector" link
6. Verify MODEL Inspector page loads
7. Click "🔧 Compiler" to return to compiler

**Expected:**
- All pages load without errors
- Navigation links are visible and clickable
- No console errors

---

### Test 2: MODEL Compiler - Full Workflow

**Goal:** Compile a project and view results

#### Step 2.1: Select Project

1. Open http://localhost:8000/model-compiler
2. Check that project dropdown is populated
3. Select "tejl-agency" (or any available project)

**Expected:**
- Dropdown shows list of projects from config/
- Can select a project

#### Step 2.2: Configure Options

1. Leave "Output Format" as "MessagePack"
2. Leave "Incremental Compilation" unchecked
3. Click "🚀 Compile MODEL"

**Expected:**
- Button is enabled
- Configuration panel is visible

#### Step 2.3: Watch Progress

1. Observe progress panel appears
2. Watch progress bar fill from 0% to 100%
3. Note progress messages and steps

**Expected:**
- Progress panel shows immediately
- Progress bar updates smoothly
- Progress message shows current step
- Updates occur every ~1 second

#### Step 2.4: View Results

1. Wait for compilation to complete
2. Check validation results stats
3. Note counts for Success/Errors/Warnings/Info

**Expected:**
- Results panel appears after completion
- Stats show accurate counts
- At least 1 success if no errors

#### Step 2.5: Download MODEL

1. Click "💾 Download MODEL"
2. Verify file downloads

**Expected:**
- Browser downloads file
- Filename format: `{job_id}.model.msgpack`
- File size > 0 bytes

#### Step 2.6: Download Report

1. Click "📋 Download Report"
2. Verify JSON report downloads

**Expected:**
- Browser downloads JSON file
- Contains validation report data

#### Step 2.7: Open Inspector

1. Click "🔍 Open in Inspector"
2. Verify Inspector opens with MODEL loaded

**Expected:**
- Inspector page opens
- MODEL is automatically loaded
- Page list is populated

---

### Test 3: MODEL Inspector - File Upload

**Goal:** Upload and inspect a MODEL file manually

#### Step 3.1: Upload via Button

1. Open http://localhost:8000/model-inspector
2. Click "📤 Upload MODEL" button
3. Select a .msgpack or .json MODEL file
4. Wait for file to parse

**Expected:**
- File picker opens
- File loads without errors
- Page list populates

#### Step 3.2: Upload via Drag & Drop

1. Drag a MODEL file onto the upload area
2. Drop the file
3. Wait for parsing

**Expected:**
- Upload area highlights on dragover
- File parses successfully
- Page list populates

---

### Test 4: MODEL Inspector - Browse Pages

**Goal:** Navigate and view page details

#### Step 4.1: Page List

1. Ensure MODEL is loaded
2. Check page count badge
3. Scroll through page list

**Expected:**
- Page count shows correct number
- All pages are listed
- List is scrollable

#### Step 4.2: Select Page

1. Click on a page in the list
2. Observe page details panel

**Expected:**
- Page item highlights
- Details panel shows on right
- Page title appears

#### Step 4.3: View URLs

1. Check URLs section
2. Verify canonical URL
3. Check hreflang URLs

**Expected:**
- Canonical URL displayed
- All language variants shown
- URLs are complete and valid

#### Step 4.4: View Sections

1. Check Sections section
2. Note section types
3. Check item counts

**Expected:**
- All sections listed
- Section types are correct
- Item counts shown where applicable

#### Step 4.5: View JSON-LD

1. Click "Show" button for JSON-LD
2. Verify JSON-LD schema displays
3. Click "Hide" to collapse

**Expected:**
- JSON-LD displays formatted
- Valid JSON structure
- Toggle works smoothly

#### Step 4.6: View Head Tags

1. Click "Show" button for Head Tags
2. Verify head tags display
3. Click "Hide" to collapse

**Expected:**
- Head tags display formatted
- Contains meta, OG, Twitter tags
- Toggle works smoothly

---

### Test 5: Search & Filter

**Goal:** Search pages by ID or URL

1. Load a MODEL in Inspector
2. Type in search box (e.g., "home")
3. Verify filtered results
4. Clear search box
5. Verify all pages reappear

**Expected:**
- Search filters page list in real-time
- Page count updates
- Matches page_id and canonical URL
- Clearing search restores all pages

---

### Test 6: Error Handling

**Goal:** Verify error messages are clear

#### Test 6.1: Invalid Project

1. Try to compile without selecting project
2. Verify error message

**Expected:**
- Clear error message appears
- Compilation does not start

#### Test 6.2: Invalid File Upload

1. Try to upload a non-MODEL file
2. Verify error message

**Expected:**
- Error message shows parse failure
- No console crashes

#### Test 6.3: Network Error

1. Stop the backend server
2. Try to compile
3. Verify error handling

**Expected:**
- Connection error message
- Graceful failure (no crash)

---

### Test 7: Format Support

**Goal:** Test both MessagePack and JSON formats

#### Test 7.1: Compile as JSON

1. Select project
2. Change format to "JSON"
3. Compile
4. Download MODEL
5. Verify filename ends with `.json`

**Expected:**
- Compilation works with JSON format
- Downloaded file is valid JSON
- File is human-readable text

#### Test 7.2: Inspect JSON MODEL

1. Upload the JSON MODEL to Inspector
2. Verify it loads correctly

**Expected:**
- JSON MODEL parses successfully
- All data displays correctly

---

## Performance Tests

### Test 8: Large Project

**Goal:** Verify performance with large MODEL

1. Compile tejl-agency (50+ pages)
2. Measure compilation time
3. Load in Inspector
4. Measure page rendering time

**Expected:**
- Compilation completes in reasonable time
- Inspector renders 50+ pages in <100ms
- Smooth scrolling through page list
- No lag when selecting pages

---

## Browser Compatibility Tests

### Test 9: Cross-Browser

**Goal:** Verify works in all major browsers

Test the full workflow in:
1. Chrome (latest)
2. Firefox (latest)
3. Safari (latest)
4. Edge 120+

**Expected:**
- All features work identically
- No browser-specific errors
- Consistent styling

---

## Regression Tests

### Test 10: Existing Features

**Goal:** Verify we didn't break anything

1. Test Site Builder works
2. Test Precompiler works
3. Test Config Canvas works

**Expected:**
- All existing features work
- No new console errors
- Navigation intact

---

## Success Criteria

### Must Pass

- [ ] All navigation links work
- [ ] Can compile a project
- [ ] Progress updates in real-time
- [ ] Can download MODEL file
- [ ] Can open Inspector from Compiler
- [ ] Can upload MODEL to Inspector
- [ ] Can browse all pages
- [ ] Can view page details
- [ ] Search/filter works
- [ ] No JavaScript console errors

### Nice to Have

- [ ] Works in all major browsers
- [ ] Handles 50+ page projects smoothly
- [ ] Error messages are helpful
- [ ] Drag & drop works flawlessly
- [ ] Both MessagePack and JSON work

---

## Known Issues / Limitations

### Current Limitations

1. **Desktop Only:** Not optimized for mobile/tablet (optional for MVP)
2. **No Resume:** Cannot resume interrupted compilation (must restart)
3. **No History:** Cannot view previous compilations (must re-compile)
4. **No Export:** Cannot export page details from Inspector (future feature)

### Future Enhancements

1. **Compilation History:** List of past compilations with timestamps
2. **Direct Edit:** Edit page in Inspector and save back to YAML
3. **Comparison View:** Compare two MODEL versions side-by-side
4. **Search Across Models:** Search multiple MODELs at once
5. **Export Features:** Export page as JSON, copy URL lists, etc.

---

## Troubleshooting

### Issue: Project dropdown empty

**Cause:** No projects in config/ directory or projects missing site_config.yaml

**Fix:**
```bash
ls config/
# Ensure at least one project folder exists with site_config.yaml
```

### Issue: Compilation fails immediately

**Cause:** Backend service not initialized or config directory invalid

**Fix:**
1. Check backend logs
2. Verify PROJECT_ROOT is correct
3. Ensure ModelCompilerService is initialized in startup

### Issue: Inspector shows "MessagePack library not loaded"

**Cause:** CDN script failed to load msgpack-lite

**Fix:**
1. Check internet connection
2. Verify CDN URL is accessible
3. Use JSON format as fallback

### Issue: Progress updates stop

**Cause:** Polling interrupted or backend hung

**Fix:**
1. Refresh the page
2. Check backend logs for errors
3. Restart backend server

---

## Test Completion Checklist

After running all tests:

- [ ] All must-pass criteria met
- [ ] No critical bugs found
- [ ] Error handling verified
- [ ] Performance acceptable
- [ ] Documentation updated
- [ ] WO-027 marked as complete

---

## Reporting Issues

If you find issues during testing:

1. **Document:** Screenshot, browser, steps to reproduce
2. **Log:** Check browser console and backend logs
3. **Report:** Create issue or update WO-027 with findings

---

**Testing Guide Version:** 1.0
**Last Updated:** 2026-02-11 18:35
