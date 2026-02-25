// editor/frontend/precompiler.js
// Precompiler Dashboard UI - Vanilla JavaScript Implementation

const API_BASE = 'http://localhost:7420';

// =============================================================================
// STATE MANAGEMENT
// =============================================================================

const state = {
    currentProject: null,
    allIssues: [],
    filteredIssues: [],
    filters: {
        severity: new Set(['ERROR', 'WARNING', 'SUGGESTION']),
        category: new Set(['ALL'])
    },
    isLoading: false,
    analysisResults: null
};

// =============================================================================
// DOM ELEMENTS
// =============================================================================

const elements = {
    projectSelector: document.getElementById('project-selector'),
    analyzeButton: document.getElementById('analyze-button'),
    resultsSummary: document.getElementById('results-summary'),
    filtersBar: document.getElementById('filters-bar'),
    issuesContainer: document.getElementById('issues-container'),
    fixAllAIButton: document.getElementById('fix-all-ai-button')
};

// =============================================================================
// INITIALIZATION
// =============================================================================

document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
    loadProjects();
});

function initEventListeners() {
    elements.analyzeButton.addEventListener('click', analyzeProject);
    elements.projectSelector.addEventListener('change', handleProjectChange);

    if (elements.fixAllAIButton) {
        elements.fixAllAIButton.addEventListener('click', handleFixAllAI);
    }
}

// =============================================================================
// PROJECT LOADING
// =============================================================================

async function loadProjects() {
    try {
        // Get list of projects from config directory
        const response = await fetch(`${API_BASE}/api/projects`);
        if (!response.ok) {
            // Fallback: use hardcoded projects if endpoint doesn't exist
            const projects = ['tejl-agency', 'demo-site'];
            populateProjectSelector(projects);
            return;
        }
        const data = await response.json();

        // Extract project IDs from the response
        // The /api/projects endpoint returns: { projects: [{ id: "...", name: "...", ... }] }
        const projectIds = data.projects ? data.projects.map(p => p.id || p.name) : [];

        if (projectIds.length > 0) {
            populateProjectSelector(projectIds);
        } else {
            // Fallback to default
            populateProjectSelector(['tejl-agency']);
        }
    } catch (error) {
        console.error('Failed to load projects:', error);
        // Fallback to default
        populateProjectSelector(['tejl-agency']);
    }
}

function populateProjectSelector(projects) {
    elements.projectSelector.innerHTML = projects.map(project =>
        `<option value="${project}">${project}</option>`
    ).join('');

    if (projects.length > 0) {
        state.currentProject = projects[0];
    }
}

function handleProjectChange(e) {
    state.currentProject = e.target.value;
    clearResults();
}

// =============================================================================
// ANALYZE PROJECT
// =============================================================================

async function analyzeProject() {
    if (!state.currentProject) {
        showToast('Please select a project', 'error');
        return;
    }

    setLoading(true);
    clearResults();

    try {
        const response = await fetch(`${API_BASE}/api/precompiler/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                project_id: state.currentProject
            })
        });

        if (!response.ok) {
            throw new Error(`Analysis failed: ${response.statusText}`);
        }

        const data = await response.json();

        if (!data.success) {
            throw new Error(data.error || 'Analysis failed');
        }

        state.analysisResults = data;
        state.allIssues = data.issues;

        renderResults(data);
        showToast(`Found ${data.total_issues} issue${data.total_issues !== 1 ? 's' : ''}`, 'info');

    } catch (error) {
        console.error('Analysis error:', error);
        showToast(error.message, 'error');
        showEmptyState('error', 'Analysis Failed', error.message);
    } finally {
        setLoading(false);
    }
}

// =============================================================================
// RENDER RESULTS
// =============================================================================

function renderResults(data) {
    // Render summary
    renderSummary(data.summary);

    // Render filters
    renderFilters(data.summary.by_category);

    // Render issues list
    applyFilters();
}

function renderSummary(summary) {
    const html = `
        <div class="severity-badges">
            ${summary.by_severity.ERROR > 0 ? `
                <div class="badge badge-error">
                    ⚠️ ${summary.by_severity.ERROR} CRITICAL ERROR${summary.by_severity.ERROR !== 1 ? 'S' : ''}
                </div>
            ` : ''}
            ${summary.by_severity.WARNING > 0 ? `
                <div class="badge badge-warning">
                    ⚠️ ${summary.by_severity.WARNING} WARNING${summary.by_severity.WARNING !== 1 ? 'S' : ''}
                </div>
            ` : ''}
            ${summary.by_severity.SUGGESTION > 0 ? `
                <div class="badge badge-info">
                    ℹ️ ${summary.by_severity.SUGGESTION} SUGGESTION${summary.by_severity.SUGGESTION !== 1 ? 'S' : ''}
                </div>
            ` : ''}
        </div>

        <div class="category-breakdown">
            <h4>Issues by Category</h4>
            <ul>
                ${Object.entries(summary.by_category).map(([category, count]) => `
                    <li>
                        <span class="category-name">${category}:</span>
                        <span class="category-count">${count}</span>
                    </li>
                `).join('')}
            </ul>
        </div>
    `;

    elements.resultsSummary.innerHTML = html;
    elements.resultsSummary.style.display = 'block';
}

function renderFilters(categoryCounts) {
    const categories = Object.keys(categoryCounts);

    const categoryButtons = categories.map(cat =>
        `<button class="filter-button" data-filter="category" data-value="${cat}">${cat}</button>`
    ).join('');

    const html = `
        <div class="filter-group">
            <span class="filter-label">Severity:</span>
            <button class="filter-button active" data-filter="severity" data-value="ERROR">Errors</button>
            <button class="filter-button active" data-filter="severity" data-value="WARNING">Warnings</button>
            <button class="filter-button active" data-filter="severity" data-value="SUGGESTION">Suggestions</button>
        </div>
        <div class="filter-group">
            <span class="filter-label">Category:</span>
            <button class="filter-button active" data-filter="category" data-value="ALL">All</button>
            ${categoryButtons}
        </div>
    `;

    elements.filtersBar.innerHTML = html;
    elements.filtersBar.style.display = 'flex';

    // Add event listeners to filter buttons
    elements.filtersBar.querySelectorAll('.filter-button').forEach(btn => {
        btn.addEventListener('click', handleFilterClick);
    });
}

function handleFilterClick(e) {
    const button = e.target;
    const filterType = button.dataset.filter;
    const value = button.dataset.value;

    if (filterType === 'severity') {
        // Toggle severity filter
        if (state.filters.severity.has(value)) {
            state.filters.severity.delete(value);
            button.classList.remove('active');
        } else {
            state.filters.severity.add(value);
            button.classList.add('active');
        }
    } else if (filterType === 'category') {
        if (value === 'ALL') {
            // Select all categories
            state.filters.category = new Set(['ALL']);
            elements.filtersBar.querySelectorAll('[data-filter="category"]').forEach(btn => {
                btn.classList.remove('active');
            });
            button.classList.add('active');
        } else {
            // Toggle specific category
            state.filters.category.delete('ALL');
            elements.filtersBar.querySelector('[data-filter="category"][data-value="ALL"]').classList.remove('active');

            if (state.filters.category.has(value)) {
                state.filters.category.delete(value);
                button.classList.remove('active');
            } else {
                state.filters.category.add(value);
                button.classList.add('active');
            }

            // If no categories selected, select ALL
            if (state.filters.category.size === 0) {
                state.filters.category.add('ALL');
                elements.filtersBar.querySelector('[data-filter="category"][data-value="ALL"]').classList.add('active');
            }
        }
    }

    applyFilters();
}

function applyFilters() {
    state.filteredIssues = state.allIssues.filter(issue => {
        const severityMatch = state.filters.severity.has(issue.severity);
        const categoryMatch = state.filters.category.has('ALL') || state.filters.category.has(issue.category);
        return severityMatch && categoryMatch;
    });

    renderIssuesList(state.filteredIssues);
}

// =============================================================================
// RENDER ISSUES LIST
// =============================================================================

function renderIssuesList(issues) {
    if (issues.length === 0) {
        showEmptyState('filter', 'No Issues Match Filters', 'Try adjusting your filter settings.');
        return;
    }

    const html = `
        <div class="issues-list">
            ${issues.map(issue => renderIssueCard(issue)).join('')}
        </div>
    `;

    elements.issuesContainer.innerHTML = html;

    // Add event listeners
    elements.issuesContainer.querySelectorAll('.issue-header').forEach(header => {
        header.addEventListener('click', toggleIssueCard);
    });

    elements.issuesContainer.querySelectorAll('.accept-button').forEach(btn => {
        btn.addEventListener('click', handleAcceptFix);
    });

    elements.issuesContainer.querySelectorAll('.forward-button').forEach(btn => {
        btn.addEventListener('click', handleForwardToAI);
    });

    elements.issuesContainer.querySelectorAll('.ignore-button').forEach(btn => {
        btn.addEventListener('click', handleIgnore);
    });

    elements.issuesContainer.querySelectorAll('.ai-fix-button').forEach(btn => {
        btn.addEventListener('click', handleAIFix);
    });
}

function renderIssueCard(issue) {
    const severityClass = issue.severity.toLowerCase();
    const hasCorrection = issue.has_correction;

    return `
        <div class="issue-card severity-${severityClass}" data-rule-id="${issue.rule_id}" data-file="${issue.affected_file}">
            <div class="issue-header">
                <div class="issue-meta">
                    <span class="severity-badge badge-${severityClass}">${issue.severity}</span>
                    <span class="category-badge">${issue.category}</span>
                    <span class="rule-id">${issue.rule_id}</span>
                </div>
                <div class="issue-file">${issue.affected_file}</div>
                <button class="expand-toggle">▶</button>
            </div>

            <div class="issue-message">
                ${escapeHtml(issue.message)}
            </div>

            <div class="issue-details">
                ${hasCorrection ? renderCorrectionDetails(issue) : renderNoCorrectionMessage(issue)}
            </div>
        </div>
    `;
}

function renderCorrectionDetails(issue) {
    return `
        <div class="proposed-fix">
            <h4>Proposed Fix</h4>
            <div class="fix-preview">${escapeHtml(issue.correction_preview)}</div>

            ${issue.correction_diff ? renderDiffViewer(issue.correction_diff) : ''}

            <div class="fix-metadata">
                <span class="action-type">${issue.correction_action.replace('_', ' ').toUpperCase()}</span>
                <span class="target-file">${issue.correction_target_file}</span>
                <span class="safety-level safety-${issue.correction_safety}">${issue.correction_safety}</span>
            </div>

            <p class="rationale">
                <strong>Why:</strong> ${escapeHtml(issue.message)}
            </p>
        </div>

        ${renderActionButtons(issue)}
    `;
}

function renderNoCorrectionMessage(issue) {
    return `
        <div class="proposed-fix">
            <p style="color: #718096;">
                No automatic correction available. Use AI Fix for intelligent resolution.
            </p>
        </div>

        <div class="action-buttons">
            <button class="ai-fix-button"
                    data-rule-id="${issue.rule_id}"
                    data-file="${issue.affected_file}"
                    data-message="${escapeHtml(issue.message)}"
                    data-field-path="${issue.field_path || ''}">
                🔮 AI Fix
            </button>
            <button class="forward-button"
                    data-rule-id="${issue.rule_id}"
                    data-file="${issue.affected_file}">
                🤖 Forward to AI
            </button>
            <button class="ignore-button"
                    data-rule-id="${issue.rule_id}"
                    data-file="${issue.affected_file}">
                ⊗ Ignore
            </button>
        </div>
    `;
}

function renderDiffViewer(diff) {
    const lines = diff.split('\n');
    const linesHtml = lines.map(line => {
        let className = 'diff-context';
        if (line.startsWith('+')) className = 'diff-addition';
        else if (line.startsWith('-')) className = 'diff-deletion';
        else if (line.startsWith('@@')) className = 'diff-hunk';

        return `<div class="${className}">${escapeHtml(line)}</div>`;
    }).join('');

    return `
        <div class="diff-viewer">
            <pre class="diff-content">${linesHtml}</pre>
        </div>
    `;
}

function renderActionButtons(issue) {
    const safetyClass = issue.correction_safety;

    return `
        <div class="action-buttons">
            <button class="accept-button safety-${safetyClass}"
                    data-rule-id="${issue.rule_id}"
                    data-file="${issue.affected_file}"
                    data-target="${issue.correction_target_file}"
                    data-action="${issue.correction_action}">
                ✓ Accept Fix
            </button>
            <button class="ai-fix-button"
                    data-rule-id="${issue.rule_id}"
                    data-file="${issue.affected_file}"
                    data-message="${escapeHtml(issue.message)}"
                    data-field-path="${issue.field_path || ''}">
                🔮 AI Fix
            </button>
            <button class="forward-button"
                    data-rule-id="${issue.rule_id}"
                    data-file="${issue.affected_file}">
                🤖 Forward to AI
            </button>
            <button class="ignore-button"
                    data-rule-id="${issue.rule_id}"
                    data-file="${issue.affected_file}">
                ⊗ Ignore
            </button>
        </div>
    `;
}

function toggleIssueCard(e) {
    const card = e.currentTarget.closest('.issue-card');
    card.classList.toggle('expanded');
}

// =============================================================================
// ACTION HANDLERS
// =============================================================================

async function handleAcceptFix(e) {
    const button = e.target;
    const ruleId = button.dataset.ruleId;
    const affectedFile = button.dataset.file;
    const targetFile = button.dataset.target;
    const action = button.dataset.action;

    // Find the issue to get correction content
    const issue = state.allIssues.find(i =>
        i.rule_id === ruleId && i.affected_file === affectedFile
    );

    if (!issue || !issue.has_correction) {
        showToast('Correction data not found', 'error');
        return;
    }

    // Get correction content from diff (simplified - in real implementation,
    // the backend should provide the actual content)
    const correctionContent = extractContentFromDiff(issue.correction_diff);

    button.disabled = true;
    button.textContent = '⏳ Applying...';

    try {
        const response = await fetch(`${API_BASE}/api/precompiler/accept-fix`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                project_id: state.currentProject,
                rule_id: ruleId,
                affected_file: affectedFile,
                correction_target_file: targetFile,
                correction_action: action,
                correction_content: correctionContent
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to apply fix');
        }

        const data = await response.json();

        if (data.success) {
            showToast('Fix applied successfully!', 'success');

            // Remove the issue from the list
            const card = button.closest('.issue-card');
            card.style.transition = 'opacity 0.3s, transform 0.3s';
            card.style.opacity = '0';
            card.style.transform = 'translateX(-20px)';

            setTimeout(() => {
                // Remove from state
                state.allIssues = state.allIssues.filter(i =>
                    !(i.rule_id === ruleId && i.affected_file === affectedFile)
                );

                // Re-render
                applyFilters();

                // Update summary
                if (state.analysisResults) {
                    state.analysisResults.total_issues--;
                    const severity = issue.severity;
                    state.analysisResults.summary.by_severity[severity]--;
                    renderSummary(state.analysisResults.summary);
                }
            }, 300);

        } else {
            throw new Error(data.error || 'Failed to apply fix');
        }

    } catch (error) {
        console.error('Accept fix error:', error);
        showToast(error.message, 'error');
        button.disabled = false;
        button.textContent = '✓ Accept Fix';
    }
}

async function handleForwardToAI(e) {
    const button = e.target;
    const ruleId = button.dataset.ruleId;
    const affectedFile = button.dataset.file;

    // Find the issue
    const issue = state.allIssues.find(i =>
        i.rule_id === ruleId && i.affected_file === affectedFile
    );

    if (!issue) {
        showToast('Issue data not found', 'error');
        return;
    }

    button.disabled = true;
    button.textContent = '⏳ Generating...';

    try {
        const response = await fetch(`${API_BASE}/api/precompiler/forward-ai`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                project_id: state.currentProject,
                rule_id: ruleId,
                affected_file: affectedFile,
                message: issue.message,
                field_path: issue.field_path || null,
                user_context: null
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to generate AI prompt');
        }

        const data = await response.json();

        if (data.success && data.guidance) {
            // Create formatted prompt
            const prompt = formatAIPrompt(issue, data);

            // Copy to clipboard
            await navigator.clipboard.writeText(prompt);

            showToast('AI prompt copied to clipboard!', 'success');

            // Optional: Show prompt in a modal
            showAIPromptModal(prompt);

        } else {
            throw new Error(data.error || 'Failed to generate guidance');
        }

    } catch (error) {
        console.error('Forward to AI error:', error);
        showToast(error.message, 'error');
    } finally {
        button.disabled = false;
        button.textContent = '🤖 Forward to AI';
    }
}

async function handleAIFix(e) {
    const button = e.target;
    const ruleId = button.dataset.ruleId;
    const affectedFile = button.dataset.file;
    const message = button.dataset.message;
    const fieldPath = button.dataset.fieldPath || null;

    const issue = state.allIssues.find(i =>
        i.rule_id === ruleId && i.affected_file === affectedFile
    );

    button.disabled = true;
    button.textContent = '⏳ AI Fixing...';

    try {
        const response = await fetch(`${API_BASE}/api/ai/fix-issue`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                project_id: state.currentProject,
                rule_id: ruleId,
                affected_file: affectedFile,
                message: message,
                field_path: fieldPath,
                issue_context: null
            })
        });

        const data = await response.json();

        if (data.success) {
            showAIFixResult(data, issue);
            showToast('AI fix generated! Check the AI Inbox.', 'success');
        } else {
            throw new Error(data.error || 'AI fix failed');
        }

    } catch (error) {
        console.error('AI fix error:', error);
        showToast('AI fix failed: ' + error.message, 'error');
    } finally {
        button.disabled = false;
        button.textContent = '🔮 AI Fix';
    }
}

function showAIFixResult(data, issue) {
    const modal = document.createElement('div');
    modal.style.cssText = `
        position: fixed; top: 0; left: 0; right: 0; bottom: 0;
        background: rgba(0,0,0,0.5); display: flex;
        align-items: center; justify-content: center; z-index: 2000;
    `;

    const yamlSection = data.yaml_fix ? `
        <div style="margin-top: 16px;">
            <strong style="color: #2d3748;">Suggested YAML Fix:</strong>
            <pre style="background: #1e293b; color: #10b981; padding: 12px; border-radius: 6px;
                        font-size: 0.8rem; overflow-x: auto; margin-top: 8px;">${escapeHtml(data.yaml_fix)}</pre>
        </div>
    ` : '';

    const inboxLink = data.conversation_id ? `
        <a href="/ai-inbox" target="_blank"
           style="display: inline-block; margin-top: 12px; padding: 8px 16px;
                  background: #667eea; color: white; border-radius: 6px;
                  text-decoration: none; font-size: 0.875rem;">
            View in AI Inbox →
        </a>
    ` : '';

    modal.innerHTML = `
        <div style="background: white; padding: 24px; border-radius: 12px;
                    max-width: 700px; max-height: 85vh; overflow-y: auto;
                    box-shadow: 0 20px 50px rgba(0,0,0,0.3); width: 90%;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                <h3 style="margin: 0; color: #2d3748;">🔮 AI Fix Suggestion</h3>
                <button onclick="this.closest('div[style*=fixed]').remove()"
                        style="background: none; border: none; font-size: 1.5rem; cursor: pointer;">✕</button>
            </div>
            <div style="background: #f7fafc; padding: 12px; border-radius: 8px; margin-bottom: 16px;
                        font-size: 0.875rem; color: #4a5568;">
                <strong>${escapeHtml(issue ? issue.rule_id : '')}</strong> — ${escapeHtml(issue ? issue.affected_file : '')}
            </div>
            <div style="font-size: 0.9rem; line-height: 1.6; color: #2d3748; white-space: pre-wrap;">${escapeHtml(data.guidance || '')}</div>
            ${yamlSection}
            ${inboxLink}
        </div>
    `;

    modal.addEventListener('click', (e) => { if (e.target === modal) modal.remove(); });
    document.body.appendChild(modal);
}

async function handleIgnore(e) {
    const button = e.target;
    const ruleId = button.dataset.ruleId;
    const affectedFile = button.dataset.file;

    // Find the issue
    const issue = state.allIssues.find(i =>
        i.rule_id === ruleId && i.affected_file === affectedFile
    );

    if (!issue) {
        showToast('Issue data not found', 'error');
        return;
    }

    // Prompt for reason
    const reason = prompt('Why are you ignoring this issue? (Optional)',
        'Intentional configuration choice');

    if (reason === null) {
        return; // User cancelled
    }

    button.disabled = true;
    button.textContent = '⏳ Ignoring...';

    try {
        const response = await fetch(`${API_BASE}/api/precompiler/ignore`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                project_id: state.currentProject,
                rule_id: ruleId,
                affected_file: affectedFile,
                field_path: issue.field_path || null,
                reason: reason || 'No reason provided'
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to ignore issue');
        }

        const data = await response.json();

        if (data.success) {
            showToast('Issue ignored', 'info');

            // Remove from list with animation
            const card = button.closest('.issue-card');
            card.style.transition = 'opacity 0.3s, transform 0.3s';
            card.style.opacity = '0';
            card.style.transform = 'translateX(20px)';

            setTimeout(() => {
                state.allIssues = state.allIssues.filter(i =>
                    !(i.rule_id === ruleId && i.affected_file === affectedFile)
                );
                applyFilters();

                // Update summary
                if (state.analysisResults) {
                    state.analysisResults.total_issues--;
                    const severity = issue.severity;
                    state.analysisResults.summary.by_severity[severity]--;
                    renderSummary(state.analysisResults.summary);
                }
            }, 300);

        } else {
            throw new Error(data.error || 'Failed to ignore issue');
        }

    } catch (error) {
        console.error('Ignore error:', error);
        showToast(error.message, 'error');
        button.disabled = false;
        button.textContent = '⊗ Ignore';
    }
}

async function handleFixAllAI() {
    const button = elements.fixAllAIButton;
    if (!state.currentProject) {
        showToast('Select a project first', 'error');
        return;
    }

    button.disabled = true;
    button.textContent = '⏳ AI Fixing All...';

    try {
        const response = await fetch(`${API_BASE}/api/ai/fix-all`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                project_id: state.currentProject,
                severity_filter: ['ERROR', 'WARNING'],
                max_issues: 10
            })
        });

        const data = await response.json();

        if (data.success) {
            showToast(`AI generated ${data.fixed_count} fixes! View in AI Inbox.`, 'success');
            if (data.conversation_id) {
                setTimeout(() => {
                    window.open('/ai-inbox', '_blank');
                }, 1500);
            }
        } else {
            throw new Error(data.error || 'Fix All failed');
        }

    } catch (error) {
        console.error('Fix All AI error:', error);
        showToast('Fix All failed: ' + error.message, 'error');
    } finally {
        button.disabled = false;
        button.textContent = '⚡ Fix All with AI';
    }
}

// =============================================================================
// UTILITY FUNCTIONS
// =============================================================================

function extractContentFromDiff(diff) {
    // Extract content from unified diff
    // This is a simplified version - the backend should provide the full content
    const lines = diff.split('\n');
    const contentLines = lines
        .filter(line => line.startsWith('+') && !line.startsWith('+++'))
        .map(line => line.substring(1));
    return contentLines.join('\n');
}

function formatAIPrompt(issue, aiResponse) {
    return `Fix the following configuration issue in ${state.currentProject}:

**Issue:** ${issue.message}
**File:** ${issue.affected_file}
**Rule:** ${issue.rule_id} (${issue.category})
**Severity:** ${issue.severity}
${issue.field_path ? `**Field:** ${issue.field_path}` : ''}

**AI Guidance:**
${aiResponse.guidance}

**Suggested Actions:**
${aiResponse.suggested_actions.map((action, i) => `${i + 1}. ${action}`).join('\n')}

${issue.has_correction ? `
**Proposed Automatic Fix:**
\`\`\`yaml
${issue.correction_diff}
\`\`\`
` : ''}

Please review and implement the appropriate fix.`;
}

function showAIPromptModal(prompt) {
    // Create a simple modal to show the prompt
    const modal = document.createElement('div');
    modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0,0,0,0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 2000;
    `;

    modal.innerHTML = `
        <div style="
            background: white;
            padding: 24px;
            border-radius: 12px;
            max-width: 600px;
            max-height: 80vh;
            overflow-y: auto;
            box-shadow: 0 20px 50px rgba(0,0,0,0.3);
        ">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
                <h3 style="margin: 0; color: #2d3748;">AI Prompt (Copied to Clipboard)</h3>
                <button onclick="this.closest('div[style*=fixed]').remove()"
                        style="background: none; border: none; font-size: 1.5rem; cursor: pointer;">✕</button>
            </div>
            <pre style="
                background: #1e293b;
                color: #e2e8f0;
                padding: 16px;
                border-radius: 8px;
                overflow-x: auto;
                font-size: 0.875rem;
                line-height: 1.6;
                white-space: pre-wrap;
            ">${escapeHtml(prompt)}</pre>
        </div>
    `;

    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.remove();
        }
    });

    document.body.appendChild(modal);
}

function setLoading(loading) {
    state.isLoading = loading;
    elements.analyzeButton.disabled = loading;
    elements.analyzeButton.textContent = loading ? '⏳ Analyzing...' : '🔍 Analyze Configs';

    if (loading) {
        showLoadingState();
    }
}

function showLoadingState() {
    elements.issuesContainer.innerHTML = `
        <div class="loading-spinner">
            <div class="spinner"></div>
        </div>
    `;
}

function showEmptyState(type, title, message) {
    const icon = type === 'error' ? '❌' : type === 'filter' ? '🔍' : '📋';

    elements.issuesContainer.innerHTML = `
        <div class="empty-state">
            <div class="empty-state-icon">${icon}</div>
            <h3>${title}</h3>
            <p>${message}</p>
        </div>
    `;
}

function clearResults() {
    state.analysisResults = null;
    state.allIssues = [];
    state.filteredIssues = [];
    elements.resultsSummary.style.display = 'none';
    elements.filtersBar.style.display = 'none';
    showEmptyState('default', 'No Analysis Yet', 'Click "Analyze Configs" to scan your project for configuration issues.');
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span style="font-size: 1.25rem;">
            ${type === 'success' ? '✓' : type === 'error' ? '✗' : 'ℹ'}
        </span>
        <span>${escapeHtml(message)}</span>
    `;

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease-out reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
