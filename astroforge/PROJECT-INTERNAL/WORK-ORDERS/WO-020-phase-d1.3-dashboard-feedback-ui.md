# Work Order WO-020

**FACTORY OF ELECTRONIC UNITS AND LOGIC – TEJL d.o.o.**
System Integration Sector

**Class:** ASTROFORGE-2025
**Reference Number:** WO-020-PHASE-D1.3
**Date:** 11.02.2026
**Executor:** TEJL Development Team

**SUBJECT:** Phase D.1.3 - Dashboard Feedback UI: Interactive Issue Resolution Interface

---

## AUTHORIZATION
Task Reference: PROJECT-ELABORATION.md, Phase D.1.3, Section "Dashboard Feedback UI"
Related Document: PHASE-D-SPECIFICATION.md, Section D.1.3
Depends On:
- WO-017 (Detection Rules Engine - COMPLETED)
- WO-018 (19 Detection Rules - COMPLETED)
- WO-019 (Auto-correction Generator - COMPLETED)

---

## OBJECTIVE

Implement the **Dashboard Feedback UI** that provides an interactive interface for reviewing, accepting, or modifying fixes proposed by the Auto-correction Generator. This bridges the gap between automated detection and user-controlled resolution.

**What This Delivers:**
- Visual interface for viewing detected issues
- Three-button action system (Accept Fix / Forward to AI / Ignore)
- Unified diff viewer for previewing changes
- Issue filtering and categorization
- Real-time feedback integration with backend
- Ignored issues persistence

**Philosophy:** Make config correction effortless - users should be able to resolve issues with a single click while maintaining full control.

---

## TECHNICAL SPECIFICATION

### Architecture Overview

```
Backend (FastAPI):
├── /api/precompiler/analyze     - Run detection + correction
├── /api/precompiler/issues      - Get current issues
├── /api/precompiler/accept-fix  - Apply correction
├── /api/precompiler/ignore      - Mark issue as ignored
└── /api/precompiler/forward-ai  - Generate AI prompt

Frontend (React/TypeScript):
├── PrecompilerPanel.tsx         - Main container
├── ResultsSummary.tsx           - Issue counts by severity
├── FiltersBar.tsx               - Severity/category filters
├── IssuesList.tsx               - Scrollable issue list
├── IssueCard.tsx                - Single issue display
├── DiffViewer.tsx               - Unified diff display
└── ActionButtons.tsx            - Three-button system
```

---

## FILES TO CREATE

### Backend Files (FastAPI)

1. **`editor/backend/routes/precompiler.py`** - Precompiler API endpoints
2. **`editor/backend/services/precompiler_service.py`** - Business logic for precompiler operations
3. **`editor/backend/models/precompiler.py`** - API request/response models

### Frontend Files (React/TypeScript)

4. **`editor/frontend/src/components/precompiler/PrecompilerPanel.tsx`** - Main container
5. **`editor/frontend/src/components/precompiler/ResultsSummary.tsx`** - Issue summary dashboard
6. **`editor/frontend/src/components/precompiler/FiltersBar.tsx`** - Filtering controls
7. **`editor/frontend/src/components/precompiler/IssuesList.tsx`** - Scrollable issue list
8. **`editor/frontend/src/components/precompiler/IssueCard.tsx`** - Single issue display
9. **`editor/frontend/src/components/precompiler/DiffViewer.tsx`** - Diff visualization
10. **`editor/frontend/src/components/precompiler/ActionButtons.tsx`** - Three-button system
11. **`editor/frontend/src/hooks/usePrecompiler.ts`** - React hook for precompiler state
12. **`editor/frontend/src/types/precompiler.ts`** - TypeScript type definitions
13. **`editor/frontend/src/styles/precompiler.css`** - Component styling

### State Management

14. **`editor/frontend/src/stores/precompilerStore.ts`** - Global state for issues/corrections
15. **`.astroforge/ignored-issues.json`** - Persisted ignored issues (created at runtime)

### Test Files

16. **`tests/unit/editor/backend/test_precompiler_routes.py`** - Backend API tests
17. **`tests/unit/editor/backend/test_precompiler_service.py`** - Service logic tests
18. **`editor/frontend/src/components/precompiler/__tests__/PrecompilerPanel.test.tsx`** - Component tests
19. **`tests/integration/test_precompiler_ui_workflow.py`** - Full workflow E2E test

---

## DETAILED SPECIFICATION

### 1. Backend API Endpoints

#### `/api/precompiler/analyze` (POST)

**Purpose:** Run detection engine + correction generator on current config

**Request:**
```json
{
  "project_name": "tejl-agency",
  "force_refresh": false
}
```

**Response:**
```json
{
  "success": true,
  "summary": {
    "total_issues": 25,
    "by_severity": {
      "ERROR": 5,
      "WARNING": 12,
      "SUGGESTION": 8
    },
    "by_category": {
      "References": 3,
      "Interlinks": 2,
      "SEO": 7,
      "Translations": 4,
      "Navigation": 5,
      "Collections": 2,
      "Assets": 1,
      "Funnels": 1
    }
  },
  "issues": [
    {
      "id": "uuid-1",
      "severity": "ERROR",
      "category": "References",
      "rule_id": "REF001",
      "message": "Referenced author 'john-doe' does not exist",
      "affected_file": "pages/blog-colllection/my-post.yaml",
      "field_path": "author",
      "proposed_fix": "Create missing author page 'john-doe'",
      "correction_available": true,
      "correction_id": "corr-uuid-1"
    }
  ],
  "corrections": [
    {
      "id": "corr-uuid-1",
      "issue_id": "uuid-1",
      "action": "create_file",
      "target_file": "pages/authors-colllection/john-doe.yaml",
      "diff": "--- /dev/null\n+++ pages/authors-colllection/john-doe.yaml\n@@ -0,0 +1,10 @@\n+page_id: john-doe\n+type: collection_item\n+title:\n+  en: John Doe\n+  sl: John Doe\n...",
      "preview": "Create missing author page 'john-doe' with bio template",
      "safety": "safe",
      "rationale": "Author 'john-doe' is referenced but does not exist"
    }
  ],
  "execution_time": 0.234
}
```

#### `/api/precompiler/accept-fix` (POST)

**Purpose:** Apply a proposed correction

**Request:**
```json
{
  "correction_id": "corr-uuid-1",
  "project_name": "tejl-agency"
}
```

**Response:**
```json
{
  "success": true,
  "backup_id": "backup-2026-02-11-14-30-45",
  "files_modified": [
    "pages/authors-colllection/john-doe.yaml"
  ],
  "message": "Correction applied successfully",
  "revalidation": {
    "passed": true,
    "new_issues_count": 0
  }
}
```

#### `/api/precompiler/ignore` (POST)

**Purpose:** Mark an issue as ignored

**Request:**
```json
{
  "issue_id": "uuid-1",
  "project_name": "tejl-agency",
  "reason": "User decision: keeping this reference for future"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Issue marked as ignored"
}
```

#### `/api/precompiler/forward-ai` (POST)

**Purpose:** Generate AI prompt template for manual intervention

**Request:**
```json
{
  "issue_id": "uuid-1",
  "project_name": "tejl-agency"
}
```

**Response:**
```json
{
  "success": true,
  "prompt": "Fix the following configuration issue:\n\nIssue: Referenced author 'john-doe' does not exist\nFile: pages/blog-colllection/my-post.yaml\nField: author\n\nProposed automatic fix:\n```yaml\n# Create pages/authors-colllection/john-doe.yaml\npage_id: john-doe\n...\n```\n\nPlease review and apply the fix, or suggest an alternative approach.",
  "message": "AI prompt generated. Paste into AI input box."
}
```

---

### 2. Frontend Components

#### PrecompilerPanel.tsx - Main Container

```typescript
import React from 'react';
import { usePrecompiler } from '../hooks/usePrecompiler';
import ResultsSummary from './ResultsSummary';
import FiltersBar from './FiltersBar';
import IssuesList from './IssuesList';

export const PrecompilerPanel: React.FC = () => {
  const {
    issues,
    corrections,
    loading,
    summary,
    filters,
    setFilters,
    analyzeConfigs,
    acceptFix,
    ignoreFix,
    forwardToAI
  } = usePrecompiler();

  return (
    <div className="precompiler-panel">
      <div className="precompiler-header">
        <h2>Config Validation & Auto-Correction</h2>
        <button
          onClick={analyzeConfigs}
          disabled={loading}
          className="analyze-button"
        >
          {loading ? 'Analyzing...' : '🔍 Analyze Configs'}
        </button>
      </div>

      {summary && (
        <>
          <ResultsSummary summary={summary} />

          <FiltersBar
            filters={filters}
            onFiltersChange={setFilters}
          />

          <IssuesList
            issues={issues}
            corrections={corrections}
            onAcceptFix={acceptFix}
            onIgnore={ignoreFix}
            onForwardToAI={forwardToAI}
          />
        </>
      )}
    </div>
  );
};
```

#### ResultsSummary.tsx - Issue Counts Dashboard

```typescript
interface ResultsSummaryProps {
  summary: {
    total_issues: number;
    by_severity: Record<string, number>;
    by_category: Record<string, number>;
  };
}

export const ResultsSummary: React.FC<ResultsSummaryProps> = ({ summary }) => {
  return (
    <div className="results-summary">
      <div className="severity-badges">
        {summary.by_severity.ERROR > 0 && (
          <div className="badge badge-error">
            ⚠️ {summary.by_severity.ERROR} CRITICAL
          </div>
        )}
        {summary.by_severity.WARNING > 0 && (
          <div className="badge badge-warning">
            ⚠️ {summary.by_severity.WARNING} WARNINGS
          </div>
        )}
        {summary.by_severity.SUGGESTION > 0 && (
          <div className="badge badge-info">
            ℹ️ {summary.by_severity.SUGGESTION} SUGGESTIONS
          </div>
        )}
      </div>

      <div className="category-breakdown">
        <h4>Issues by Category:</h4>
        <ul>
          {Object.entries(summary.by_category).map(([category, count]) => (
            <li key={category}>
              <span className="category-name">{category}:</span>
              <span className="category-count">{count}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};
```

#### IssueCard.tsx - Single Issue Display with Actions

```typescript
interface IssueCardProps {
  issue: Issue;
  correction: Correction | null;
  onAcceptFix: (correctionId: string) => Promise<void>;
  onIgnore: (issueId: string) => Promise<void>;
  onForwardToAI: (issueId: string) => Promise<void>;
}

export const IssueCard: React.FC<IssueCardProps> = ({
  issue,
  correction,
  onAcceptFix,
  onIgnore,
  onForwardToAI
}) => {
  const [expanded, setExpanded] = React.useState(false);
  const [applying, setApplying] = React.useState(false);

  const handleAccept = async () => {
    if (!correction) return;
    setApplying(true);
    try {
      await onAcceptFix(correction.id);
    } finally {
      setApplying(false);
    }
  };

  return (
    <div className={`issue-card severity-${issue.severity.toLowerCase()}`}>
      <div className="issue-header" onClick={() => setExpanded(!expanded)}>
        <div className="issue-meta">
          <span className={`severity-badge badge-${issue.severity.toLowerCase()}`}>
            {issue.severity}
          </span>
          <span className="category-badge">{issue.category}</span>
          <span className="rule-id">{issue.rule_id}</span>
        </div>
        <div className="issue-file">{issue.affected_file}</div>
        <button className="expand-toggle">
          {expanded ? '▼' : '▶'}
        </button>
      </div>

      <div className="issue-message">
        {issue.message}
      </div>

      {expanded && correction && (
        <div className="issue-details">
          <div className="proposed-fix">
            <h4>Proposed Fix:</h4>
            <p>{correction.preview}</p>

            <DiffViewer diff={correction.diff} />

            <div className="fix-metadata">
              <span className="action-type">{correction.action}</span>
              <span className="target-file">{correction.target_file}</span>
              <span className={`safety-level safety-${correction.safety}`}>
                {correction.safety}
              </span>
            </div>

            <p className="rationale">
              <strong>Why:</strong> {correction.rationale}
            </p>
          </div>

          <ActionButtons
            onAccept={handleAccept}
            onForward={() => onForwardToAI(issue.id)}
            onIgnore={() => onIgnore(issue.id)}
            applying={applying}
            safety={correction.safety}
          />
        </div>
      )}
    </div>
  );
};
```

#### DiffViewer.tsx - Unified Diff Display

```typescript
interface DiffViewerProps {
  diff: string;
}

export const DiffViewer: React.FC<DiffViewerProps> = ({ diff }) => {
  const lines = diff.split('\n');

  const getLineClass = (line: string): string => {
    if (line.startsWith('+')) return 'diff-addition';
    if (line.startsWith('-')) return 'diff-deletion';
    if (line.startsWith('@@')) return 'diff-hunk';
    return 'diff-context';
  };

  return (
    <div className="diff-viewer">
      <pre className="diff-content">
        {lines.map((line, idx) => (
          <div key={idx} className={getLineClass(line)}>
            {line}
          </div>
        ))}
      </pre>
    </div>
  );
};
```

#### ActionButtons.tsx - Three-Button System

```typescript
interface ActionButtonsProps {
  onAccept: () => Promise<void>;
  onForward: () => Promise<void>;
  onIgnore: () => Promise<void>;
  applying: boolean;
  safety: 'safe' | 'review' | 'dangerous';
}

export const ActionButtons: React.FC<ActionButtonsProps> = ({
  onAccept,
  onForward,
  onIgnore,
  applying,
  safety
}) => {
  return (
    <div className="action-buttons">
      <button
        onClick={onAccept}
        disabled={applying}
        className={`accept-button safety-${safety}`}
        title={safety === 'safe' ? 'Safe to apply automatically' : 'Review recommended'}
      >
        {applying ? '⏳ Applying...' : '✓ Accept Fix'}
      </button>

      <button
        onClick={onForward}
        disabled={applying}
        className="forward-button"
        title="Generate AI prompt for manual intervention"
      >
        🤖 Forward to AI
      </button>

      <button
        onClick={onIgnore}
        disabled={applying}
        className="ignore-button"
        title="Mark as acknowledged, don't show again"
      >
        ⊗ Ignore
      </button>
    </div>
  );
};
```

---

### 3. State Management Hook

#### usePrecompiler.ts

```typescript
import { useState, useCallback } from 'react';
import { Issue, Correction, PrecompilerSummary } from '../types/precompiler';
import { precompilerAPI } from '../api/precompiler';

export const usePrecompiler = () => {
  const [issues, setIssues] = useState<Issue[]>([]);
  const [corrections, setCorrections] = useState<Map<string, Correction>>(new Map());
  const [summary, setSummary] = useState<PrecompilerSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState({
    severity: new Set(['ERROR', 'WARNING', 'SUGGESTION']),
    category: new Set<string>(),
  });

  const analyzeConfigs = useCallback(async () => {
    setLoading(true);
    try {
      const result = await precompilerAPI.analyze('tejl-agency');
      setIssues(result.issues);

      const corrMap = new Map();
      result.corrections.forEach(corr => {
        corrMap.set(corr.issue_id, corr);
      });
      setCorrections(corrMap);
      setSummary(result.summary);
    } catch (error) {
      console.error('Analysis failed:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  const acceptFix = useCallback(async (correctionId: string) => {
    const result = await precompilerAPI.acceptFix(correctionId, 'tejl-agency');

    if (result.success) {
      // Remove resolved issue from list
      const correction = Array.from(corrections.values()).find(c => c.id === correctionId);
      if (correction) {
        setIssues(prev => prev.filter(i => i.id !== correction.issue_id));
      }

      // Re-analyze to check for new issues
      await analyzeConfigs();
    }
  }, [corrections, analyzeConfigs]);

  const ignoreFix = useCallback(async (issueId: string) => {
    await precompilerAPI.ignore(issueId, 'tejl-agency');
    setIssues(prev => prev.filter(i => i.id !== issueId));
  }, []);

  const forwardToAI = useCallback(async (issueId: string) => {
    const result = await precompilerAPI.forwardToAI(issueId, 'tejl-agency');

    // Copy prompt to clipboard
    await navigator.clipboard.writeText(result.prompt);

    alert('AI prompt copied to clipboard! Paste into AI chat to resolve manually.');
  }, []);

  const filteredIssues = issues.filter(issue => {
    const severityMatch = filters.severity.has(issue.severity);
    const categoryMatch = filters.category.size === 0 || filters.category.has(issue.category);
    return severityMatch && categoryMatch;
  });

  return {
    issues: filteredIssues,
    corrections,
    summary,
    loading,
    filters,
    setFilters,
    analyzeConfigs,
    acceptFix,
    ignoreFix,
    forwardToAI,
  };
};
```

---

## ACCEPTANCE CRITERIA

**Backend:**
- [ ] All 4 API endpoints implemented and tested
- [ ] Integration with DetectionEngine and CorrectionEngine
- [ ] Ignored issues persistence (`.astroforge/ignored-issues.json`)
- [ ] Backup system integration for safe writes
- [ ] Error handling for all edge cases

**Frontend:**
- [ ] All 10 React components implemented
- [ ] Three-button action system fully functional
- [ ] Diff viewer displays unified diffs correctly
- [ ] Filters work for severity and category
- [ ] Real-time updates after accepting fixes
- [ ] Responsive design for various screen sizes

**Integration:**
- [ ] Full workflow: Analyze → View Issues → Accept Fix → Re-validate
- [ ] Forward to AI generates correct prompt template
- [ ] Ignore functionality persists across sessions
- [ ] No regressions in existing dashboard features

**Quality:**
- [ ] 100% MyPy strict compliance (backend)
- [ ] 100% TypeScript strict mode (frontend)
- [ ] Unit tests for all components and services
- [ ] Integration test for full workflow
- [ ] All tests passing

---

## VERIFICATION STEPS

1. **Backend API Tests:**
   ```bash
   poetry run pytest tests/unit/editor/backend/test_precompiler_routes.py -v
   poetry run pytest tests/unit/editor/backend/test_precompiler_service.py -v
   ```
   Expected: All tests pass

2. **Frontend Component Tests:**
   ```bash
   cd editor/frontend
   npm test -- --coverage
   ```
   Expected: All component tests pass

3. **Integration Test:**
   ```bash
   poetry run pytest tests/integration/test_precompiler_ui_workflow.py -v
   ```
   Expected: Full workflow works end-to-end

4. **Manual Verification:**
   - Start dashboard: `just start-dashboard`
   - Navigate to Precompiler panel
   - Click "Analyze Configs"
   - Verify issues display correctly
   - Test "Accept Fix" - should apply correction
   - Test "Forward to AI" - should copy prompt
   - Test "Ignore" - should remove from list
   - Verify diff viewer shows changes clearly
   - Test filters - should filter issues correctly

5. **Type Checking:**
   ```bash
   # Backend
   poetry run mypy editor/backend --strict

   # Frontend
   cd editor/frontend
   npm run type-check
   ```
   Expected: 0 errors

---

## EXPECTED OUTCOME

**Deliverables:**
- ✅ 3 backend files (routes, service, models)
- ✅ 10 frontend components (React/TypeScript)
- ✅ 1 state management hook
- ✅ 1 type definitions file
- ✅ 1 CSS file
- ✅ 4 test files
- ✅ 100% type safety (MyPy + TypeScript strict)

**Capabilities:**
- ✅ Visual interface for viewing all detected issues
- ✅ Three-button action system for each issue
- ✅ Diff viewer with syntax highlighting
- ✅ Real-time feedback after applying fixes
- ✅ Issue filtering by severity and category
- ✅ Ignored issues persistence
- ✅ AI prompt generation for manual intervention
- ✅ Safe write-back with backup system

**User Experience:**
- User clicks "Analyze Configs"
- Dashboard shows summary: X errors, Y warnings, Z suggestions
- User expands issue to see details
- Diff preview shows exactly what will change
- User clicks "Accept Fix" → Files updated automatically
- Dashboard re-validates and shows new state
- Issue resolved and removed from list

---

## FILES CHANGED

### Backend (3 files, ~800 lines)
| File | Lines | Action |
|------|-------|--------|
| `editor/backend/routes/precompiler.py` | 280 | Created |
| `editor/backend/services/precompiler_service.py` | 380 | Created |
| `editor/backend/models/precompiler.py` | 140 | Created |

### Frontend (13 files, ~2,400 lines)
| File | Lines | Action |
|------|-------|--------|
| `editor/frontend/src/components/precompiler/PrecompilerPanel.tsx` | 180 | Created |
| `editor/frontend/src/components/precompiler/ResultsSummary.tsx` | 120 | Created |
| `editor/frontend/src/components/precompiler/FiltersBar.tsx` | 160 | Created |
| `editor/frontend/src/components/precompiler/IssuesList.tsx` | 140 | Created |
| `editor/frontend/src/components/precompiler/IssueCard.tsx` | 320 | Created |
| `editor/frontend/src/components/precompiler/DiffViewer.tsx` | 180 | Created |
| `editor/frontend/src/components/precompiler/ActionButtons.tsx` | 140 | Created |
| `editor/frontend/src/hooks/usePrecompiler.ts` | 280 | Created |
| `editor/frontend/src/types/precompiler.ts` | 160 | Created |
| `editor/frontend/src/api/precompiler.ts` | 240 | Created |
| `editor/frontend/src/styles/precompiler.css` | 420 | Created |
| `editor/frontend/src/App.tsx` | 20 | Modified |
| `editor/frontend/package.json` | 10 | Modified |

### Tests (4 files, ~1,200 lines)
| File | Lines | Tests |
|------|-------|-------|
| `tests/unit/editor/backend/test_precompiler_routes.py` | 380 | 18 |
| `tests/unit/editor/backend/test_precompiler_service.py` | 420 | 21 |
| `editor/frontend/src/components/precompiler/__tests__/PrecompilerPanel.test.tsx` | 280 | 14 |
| `tests/integration/test_precompiler_ui_workflow.py` | 120 | 5 |

**Total:** 20 files, ~4,400 lines

---

## TIME EXPENDITURE

**Estimated:** 2 weeks (80 hours, human developer)
- Week 1: Backend + Frontend components (40h)
- Week 2: Integration + Testing + Polish (40h)

**Actual:** TBD (Will be updated upon completion)

**Target:** Complete in 1 week with AI-assisted parallel execution

---

## MATERIAL EXPENDITURE

Consumables

---

## STATUS
🔄 **IN PROGRESS** - Work Order initialized, implementation starting

---

**Created:** 2026-02-11
**Last Updated:** 2026-02-11
**Completed:** TBD

---

## NOTES

**Dependencies:**
- Requires WO-017 (Detection Rules Engine) ✅ COMPLETE
- Requires WO-018 (19 Detection Rules) ✅ COMPLETE
- Requires WO-019 (Auto-correction Generator) ✅ COMPLETE
- Required by WO-021 (Write-back System with Undo)

**Next Actions:**
1. Create backend API routes and service
2. Implement frontend React components
3. Create state management hook
4. Implement diff viewer component
5. Add styling and responsive design
6. Write comprehensive tests
7. Test full workflow manually
8. Update registry.json
9. Create WO-021 for Write-back System

**Technical Notes:**
- Use React for frontend (existing dashboard uses React)
- Diff viewer uses CSS for syntax highlighting (no external lib needed)
- API uses FastAPI (consistent with existing backend)
- State management uses React hooks (no Redux needed for this scope)
- Ignored issues stored in `.astroforge/ignored-issues.json`
- Three-button system is the core UX innovation

**Design Decisions:**
- Diff viewer: Custom implementation (lighter than Monaco Editor)
- State management: React hooks (simpler than Redux for this scope)
- Styling: Plain CSS (avoid adding new dependencies)
- API design: RESTful (consistent with existing endpoints)

---
