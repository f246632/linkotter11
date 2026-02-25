/**
 * MODEL Compiler Frontend
 *
 * Provides browser-based interface for MODEL compilation with real-time
 * progress updates and validation results display.
 *
 * Features:
 * - Project selection from config/ directory
 * - Format selection (MessagePack/JSON)
 * - Incremental compilation option
 * - Real-time progress polling (1s interval)
 * - Validation results display
 * - Download compiled MODEL
 * - Open in Inspector
 *
 * API Endpoints:
 * - POST /api/model/compile - Start compilation
 * - GET /api/model/status/{job_id} - Check status
 * - GET /api/model/download/{job_id} - Download MODEL
 */

// =============================================================================
// STATE MANAGEMENT
// =============================================================================

let currentJobId = null;
let pollingInterval = null;
let currentFormat = 'msgpack';

// =============================================================================
// INITIALIZATION
// =============================================================================

document.addEventListener('DOMContentLoaded', async () => {
    console.log('MODEL Compiler UI initialized');
    await loadProjects();
    setupEventListeners();
});

// =============================================================================
// PROJECT LOADING
// =============================================================================

/**
 * Load available projects from config/ directory
 */
async function loadProjects() {
    const selectElement = document.getElementById('project-select');

    try {
        // List directories in config/
        const response = await fetch('/api/config/list-projects');

        if (!response.ok) {
            throw new Error(`Failed to load projects: ${response.statusText}`);
        }

        const projects = await response.json();

        // Clear loading option
        selectElement.innerHTML = '';

        if (projects.length === 0) {
            selectElement.innerHTML = '<option value="">No projects found</option>';
            document.getElementById('compile-btn').disabled = true;
            return;
        }

        // Add projects to dropdown
        projects.forEach(project => {
            const option = document.createElement('option');
            option.value = project;
            option.textContent = project;
            selectElement.appendChild(option);
        });

        console.log(`Loaded ${projects.length} projects`);

    } catch (error) {
        console.error('Error loading projects:', error);
        selectElement.innerHTML = '<option value="">Error loading projects</option>';
        showError(`Failed to load projects: ${error.message}`);
    }
}

// =============================================================================
// EVENT LISTENERS
// =============================================================================

function setupEventListeners() {
    document.getElementById('compile-btn').addEventListener('click', startCompilation);
    document.getElementById('download-model-btn').addEventListener('click', downloadModel);
    document.getElementById('download-report-btn').addEventListener('click', downloadReport);
    document.getElementById('inspect-btn').addEventListener('click', openInspector);
    document.getElementById('compile-again-btn').addEventListener('click', resetUI);

    // Track format selection
    document.getElementById('format-select').addEventListener('change', (e) => {
        currentFormat = e.target.value;
    });
}

// =============================================================================
// COMPILATION WORKFLOW
// =============================================================================

/**
 * Start MODEL compilation
 */
async function startCompilation() {
    const projectSelect = document.getElementById('project-select');
    const formatSelect = document.getElementById('format-select');
    const incrementalCheck = document.getElementById('incremental-check');
    const compileBtn = document.getElementById('compile-btn');

    const project = projectSelect.value;
    const format = formatSelect.value;
    const incremental = incrementalCheck.checked;

    if (!project) {
        showError('Please select a project');
        return;
    }

    // Disable UI during compilation
    compileBtn.disabled = true;
    projectSelect.disabled = true;
    formatSelect.disabled = true;
    incrementalCheck.disabled = true;

    // Hide error panel
    document.getElementById('error-panel').classList.add('hidden');

    // Hide results panel from previous compilation
    document.getElementById('results-panel').classList.add('hidden');

    // Show progress panel
    document.getElementById('progress-panel').classList.remove('hidden');

    // Reset progress
    updateProgress(0, 'Starting compilation...', '');

    try {
        console.log(`Starting compilation: project=${project}, format=${format}, incremental=${incremental}`);

        const response = await fetch('/api/model/compile', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                config_dir: `config/${project}`,
                output_format: format,
                incremental: incremental
            })
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP ${response.status}: ${response.statusText}`);
        }

        const data = await response.json();
        currentJobId = data.job_id;
        currentFormat = format;

        console.log(`Compilation started: job_id=${currentJobId}`);

        // Start polling for status
        startPolling();

    } catch (error) {
        console.error('Compilation failed:', error);
        showError(`Compilation failed: ${error.message}`);

        // Re-enable UI
        compileBtn.disabled = false;
        projectSelect.disabled = false;
        formatSelect.disabled = false;
        incrementalCheck.disabled = false;

        // Hide progress panel
        document.getElementById('progress-panel').classList.add('hidden');
    }
}

/**
 * Start polling for compilation status
 */
function startPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
    }

    pollingInterval = setInterval(async () => {
        try {
            const response = await fetch(`/api/model/status/${currentJobId}`);

            if (!response.ok) {
                throw new Error(`Status check failed: ${response.statusText}`);
            }

            const status = await response.json();

            console.log(`Status update: status=${status.status}, progress=${status.progress}`);

            // Update progress display
            updateProgress(
                status.progress || 0,
                status.message || 'Processing...',
                status.current_step || ''
            );

            // Check if completed or failed
            if (status.status === 'completed') {
                stopPolling();
                handleCompilationComplete(status);
            } else if (status.status === 'failed') {
                stopPolling();
                handleCompilationFailed(status);
            }

        } catch (error) {
            console.error('Status check error:', error);
            stopPolling();
            showError(`Status check failed: ${error.message}`);
            resetUI();
        }
    }, 1000); // Poll every 1 second
}

/**
 * Stop polling
 */
function stopPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
        console.log('Stopped polling');
    }
}

/**
 * Update progress display
 */
function updateProgress(progress, message, step) {
    const progressFill = document.getElementById('progress-fill');
    const progressMessage = document.getElementById('progress-message');
    const progressStep = document.getElementById('progress-step');

    const percentage = Math.round(progress * 100);
    progressFill.style.width = `${percentage}%`;
    progressFill.textContent = `${percentage}%`;

    progressMessage.textContent = message;
    progressStep.textContent = step;
}

/**
 * Handle successful compilation
 */
function handleCompilationComplete(status) {
    console.log('Compilation completed successfully', status);

    // Hide progress panel
    document.getElementById('progress-panel').classList.add('hidden');

    // Show results panel
    document.getElementById('results-panel').classList.remove('hidden');

    // Extract validation stats
    let successCount = 0;
    let errorCount = 0;
    let warningCount = 0;
    let infoCount = 0;

    if (status.stats && status.stats.validation_report) {
        const report = status.stats.validation_report;
        errorCount = report.errors || 0;
        warningCount = report.warnings || 0;
        infoCount = report.info || 0;
        successCount = (errorCount === 0) ? 1 : 0;
    } else {
        // No validation report - assume success
        successCount = 1;
    }

    // Update stats display
    document.getElementById('success-count').textContent = successCount;
    document.getElementById('error-count').textContent = errorCount;
    document.getElementById('warning-count').textContent = warningCount;
    document.getElementById('info-count').textContent = infoCount;

    // Re-enable UI
    resetUIControls();
}

/**
 * Handle failed compilation
 */
function handleCompilationFailed(status) {
    console.error('Compilation failed', status);

    // Hide progress panel
    document.getElementById('progress-panel').classList.add('hidden');

    // Show error
    showError(status.error || 'Compilation failed with unknown error');

    // Re-enable UI
    resetUIControls();
}

// =============================================================================
// DOWNLOAD ACTIONS
// =============================================================================

/**
 * Download compiled MODEL file
 */
function downloadModel() {
    if (!currentJobId) {
        showError('No MODEL available to download');
        return;
    }

    console.log(`Downloading MODEL: job_id=${currentJobId}`);

    // Trigger download via browser
    const url = `/api/model/download/${currentJobId}`;
    window.location.href = url;
}

/**
 * Download validation report
 */
async function downloadReport() {
    if (!currentJobId) {
        showError('No validation report available');
        return;
    }

    try {
        console.log(`Downloading validation report: job_id=${currentJobId}`);

        const response = await fetch(`/api/model/validation/${currentJobId}`);

        if (!response.ok) {
            throw new Error(`Failed to fetch validation report: ${response.statusText}`);
        }

        const data = await response.json();

        // Convert to JSON and download
        const jsonStr = JSON.stringify(data.report, null, 2);
        const blob = new Blob([jsonStr], { type: 'application/json' });
        const url = URL.createObjectURL(blob);

        const a = document.createElement('a');
        a.href = url;
        a.download = `validation-report-${currentJobId}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        console.log('Validation report downloaded');

    } catch (error) {
        console.error('Error downloading validation report:', error);
        showError(`Failed to download report: ${error.message}`);
    }
}

/**
 * Open MODEL in Inspector
 */
function openInspector() {
    if (!currentJobId) {
        showError('No MODEL available to inspect');
        return;
    }

    console.log(`Opening in Inspector: job_id=${currentJobId}`);

    // Navigate to Inspector with job_id parameter
    window.location.href = `/model-inspector?job_id=${currentJobId}&format=${currentFormat}`;
}

// =============================================================================
// UI HELPERS
// =============================================================================

/**
 * Show error message
 */
function showError(message) {
    const errorPanel = document.getElementById('error-panel');
    const errorText = document.getElementById('error-text');

    errorText.textContent = message;
    errorPanel.classList.remove('hidden');

    // Scroll to error
    errorPanel.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

/**
 * Reset UI to initial state
 */
function resetUI() {
    // Stop any active polling
    stopPolling();

    // Reset state
    currentJobId = null;

    // Hide all panels except config
    document.getElementById('error-panel').classList.add('hidden');
    document.getElementById('progress-panel').classList.add('hidden');
    document.getElementById('results-panel').classList.add('hidden');

    // Re-enable controls
    resetUIControls();

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/**
 * Re-enable UI controls
 */
function resetUIControls() {
    document.getElementById('compile-btn').disabled = false;
    document.getElementById('project-select').disabled = false;
    document.getElementById('format-select').disabled = false;
    document.getElementById('incremental-check').disabled = false;
}

// =============================================================================
// CLEANUP
// =============================================================================

// Stop polling when page is unloaded
window.addEventListener('beforeunload', () => {
    stopPolling();
});
