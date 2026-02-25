# Precompiler Dashboard - Quick Start Guide

## What is the Precompiler Dashboard?

An interactive web interface for detecting and fixing configuration issues in ASTROFORGE projects. It helps you:

- **Find problems** before generation (missing references, broken links, SEO issues)
- **Fix issues automatically** with one-click corrections
- **Get AI help** for complex problems
- **Ignore intentional choices** to avoid false positives

## Getting Started in 3 Steps

### 1. Start the Backend

```bash
cd editor/backend
poetry run uvicorn main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://localhost:7420
INFO:     Precompiler service initialized with root: /path/to/ASTROFORGE-V2
```

### 2. Open the Dashboard

Open your browser and navigate to:

```
http://localhost:7420/precompiler
```

### 3. Analyze Your Project

1. **Select a project** from the dropdown (e.g., `tejl-agency`)
2. **Click "🔍 Analyze Configs"**
3. **Wait 1-3 seconds** for analysis to complete
4. **Review the results** - issues are grouped by severity and category

## Understanding the Dashboard

### Results Summary

Shows at-a-glance metrics:
- **⚠️ X CRITICAL ERRORS** - Must be fixed before generation
- **⚠️ X WARNINGS** - Should be fixed, but not blocking
- **ℹ️ X SUGGESTIONS** - Optional improvements

### Issue Cards

Each issue shows:
- **Severity badge** - ERROR (red), WARNING (orange), SUGGESTION (blue)
- **Category badge** - References, SEO, Translations, etc.
- **Rule ID** - Unique identifier (e.g., REF002)
- **Affected file** - Which config file has the problem
- **Message** - Clear description of the issue

Click any card to **expand** and see:
- Detailed explanation
- Proposed automatic fix (if available)
- Diff preview showing exact changes
- Three action buttons

### Three-Button Action System

Every issue gives you three choices:

#### ✓ Accept Fix (Green)
- Applies the automatic correction
- Creates a backup (for modifications/deletions)
- Removes the issue from the list
- Re-validates automatically

**When to use**: When the automatic fix looks correct

#### 🤖 Forward to AI (Blue)
- Generates a detailed prompt with context
- Copies prompt to clipboard
- Shows prompt in a modal
- Paste into Claude Code for manual resolution

**When to use**: When you need human judgment or the fix requires context

#### ⊗ Ignore (Gray)
- Marks the issue as intentional
- Asks for a reason (for documentation)
- Won't show up in future analyses
- Saved to `.astroforge/ignored-issues.json`

**When to use**: When the "issue" is actually intentional (e.g., homepage has no meta description by design)

## Example Workflow

### Scenario: Missing Author Reference

**1. Analysis detects issue:**
```
ERROR - References - REF002
Referenced author 'john-doe' does not exist
File: pages/blog-colllection/my-post.yaml
```

**2. Expand the card to see:**
- **Proposed Fix**: Create missing author page 'john-doe'
- **Diff Preview**:
  ```diff
  --- /dev/null
  +++ pages/authors-colllection/john-doe.yaml
  @@ -0,0 +1,5 @@
  +page_id: john-doe
  +title:
  +  en: John Doe
  +  sl: John Doe
  ```
- **Safety Level**: Safe (green button)

**3. Choose action:**

**Option A: Accept Fix** (Recommended for this case)
- Click "✓ Accept Fix"
- File `pages/authors-colllection/john-doe.yaml` is created
- Issue disappears from list
- You can edit the file later to add bio, photo, etc.

**Option B: Forward to AI**
- Click "🤖 Forward to AI"
- Prompt copied to clipboard
- Paste into Claude: *"This post references a guest author who shouldn't be in our author database. Should I remove the reference or add a 'Guest Author' entry?"*
- Claude provides contextual guidance

**Option C: Ignore**
- Click "⊗ Ignore"
- Enter reason: "This is a placeholder for a guest post author"
- Issue won't show up again

## Common Issues and Fixes

### Missing References
**Issue**: `Referenced author/category/tag 'X' does not exist`
**Fix**: Accept automatic creation, then customize the generated file

### Broken Interlinks
**Issue**: `Interlink references non-existent page 'X'`
**Fix**: Accept fix to create the page, or forward to AI if page shouldn't exist

### SEO Problems
**Issue**: `Meta description missing/too long/too short`
**Fix**: Forward to AI - needs human judgment on wording

### Translation Gaps
**Issue**: `Field 'X' missing translation for language 'sl'`
**Fix**: Forward to AI - needs human translation

### Navigation Issues
**Issue**: `Navigation links to non-existent page 'X'`
**Fix**: Accept fix to create page, or forward to AI to update navigation

## Filtering Results

Use filters to focus on specific issues:

### By Severity
- Click **Errors** to show only critical issues
- Click **Warnings** to show medium-priority issues
- Click **Suggestions** to show optional improvements
- Multiple can be selected simultaneously

### By Category
- Click **All** to see everything
- Click specific category to focus (e.g., **SEO**, **References**)
- Only one category can be selected at a time

## Tips & Best Practices

### 1. Fix Errors First
Always resolve ERROR-level issues before WARNING/SUGGESTION. Errors will block generation.

### 2. Review Diffs Carefully
Even for "safe" fixes, expand the card and review the diff before accepting. Ensure it matches your intent.

### 3. Use Ignore Wisely
Only ignore issues that are truly intentional. Document the reason clearly for future reference.

### 4. Re-analyze After Fixes
After accepting several fixes, click "🔍 Analyze Configs" again. Some fixes may create new issues (e.g., newly created files need content).

### 5. Forward Complex Issues
Don't try to force automatic fixes for issues requiring business logic. Forward to AI and explain the context.

### 6. Check Ignored Issues
Periodically review `.astroforge/ignored-issues.json` to ensure ignored issues are still intentional.

## Keyboard Shortcuts

- **Click issue header**: Expand/collapse details
- **Esc** (in modal): Close AI prompt modal
- **Ctrl/Cmd + F**: Browser find (search within issues list)

## Troubleshooting

### "No projects in dropdown"
**Solution**: Ensure you have at least one project in `config/` with `site_config.yaml`

### "Analysis failed: 500 error"
**Solution**: Check backend logs. Likely a Python import issue or missing dependencies.
```bash
cd editor/backend
poetry install
```

### "Accept Fix failed"
**Solution**: Check file permissions. The backend needs write access to `config/<project>/`.

### "Nothing happens when clicking buttons"
**Solution**: Open browser console (F12) to see JavaScript errors. Likely a network issue or CORS problem.

### "Diff viewer shows garbled text"
**Solution**: Ensure your config files are UTF-8 encoded. The diff viewer expects UTF-8.

## Advanced Features

### Ignored Issues File

Located at `.astroforge/ignored-issues.json`, this file persists ignored issues:

```json
{
  "tejl-agency": [
    {
      "rule_id": "SEO003",
      "affected_file": "pages/home.yaml",
      "field_path": "meta_description",
      "reason": "Homepage intentionally has no meta description",
      "ignored_at": "2026-02-11T14:30:00Z"
    }
  ]
}
```

You can manually edit this file to remove ignored issues if they become relevant again.

### Safety Levels

The safety level affects button styling:

- **Safe** (green): High confidence, unlikely to cause problems
- **Review** (orange): Medium confidence, review diff carefully
- **Dangerous** (red): Low confidence, high impact, needs careful review

### Backup System

When accepting a fix that modifies or deletes a file, a backup is created:

```
config/<project>/.backups/<timestamp>-<filename>
```

You can manually restore from backups if needed.

## What's Next?

After fixing issues in the Precompiler Dashboard:

1. **Re-analyze** to ensure all issues are resolved
2. **Generate the site** using the main ASTROFORGE generator
3. **Preview** the generated site
4. **Deploy** when ready

## Getting Help

- **Documentation**: See `editor/frontend/PRECOMPILER-UI-README.md`
- **Backend API**: See `editor/backend/routes/precompiler.py`
- **Service logic**: See `editor/backend/services/precompiler_service.py`
- **Detection rules**: See `src_py/precompiler/rules/`

---

**Happy fixing! 🔧**
