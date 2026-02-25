// editor/frontend/app.js

const API_BASE = 'http://localhost:7420';

// Color mapping for section types
const SECTION_COLORS = {
    metadata: '#4A90E2',
    languages: '#7B68EE',
    navigation: '#50C878',
    social: '#FF6B6B',
    seo: '#FFB84D',
    astro: '#95A5A6',
};

// DOM Elements
const yamlInput = document.getElementById('yaml-input');
const visualizeBtn = document.getElementById('visualize-btn');
const loadTejlBtn = document.getElementById('load-tejl-btn');
const canvasContainer = document.getElementById('canvas-container');
const canvasViewport = document.getElementById('canvas-viewport');
const canvasContent = document.getElementById('canvas-content');
const sectionCount = document.getElementById('section-count');
const statusIndicator = document.getElementById('status-indicator');
const zoomInBtn = document.getElementById('zoom-in');
const zoomOutBtn = document.getElementById('zoom-out');
const resetViewBtn = document.getElementById('reset-view');
const zoomIndicator = document.getElementById('zoom-indicator');

// AI Generator Elements
const aiPrompt = document.getElementById('ai-prompt');
const generateBtn = document.getElementById('generate-btn');
const btnOptions = document.querySelectorAll('.btn-option');

// Canvas Zoom and Pan State
let zoom = 1;
let panX = 0;
let panY = 0;
let isDragging = false;
let dragStartX = 0;
let dragStartY = 0;

const MIN_ZOOM = 0.25;
const MAX_ZOOM = 3;
const ZOOM_STEP = 0.1;

// Event Listeners
visualizeBtn.addEventListener('click', visualizeConfig);
loadTejlBtn.addEventListener('click', loadTejlConfig);
generateBtn.addEventListener('click', generateConfig);
zoomInBtn.addEventListener('click', () => zoomCanvas(ZOOM_STEP));
zoomOutBtn.addEventListener('click', () => zoomCanvas(-ZOOM_STEP));
resetViewBtn.addEventListener('click', resetCanvasView);

// Canvas Pan and Zoom Event Listeners
canvasViewport.addEventListener('wheel', handleWheel, { passive: false });
canvasViewport.addEventListener('mousedown', handleMouseDown);
canvasViewport.addEventListener('mousemove', handleMouseMove);
canvasViewport.addEventListener('mouseup', handleMouseUp);
canvasViewport.addEventListener('mouseleave', handleMouseUp);

// Button group toggle
btnOptions.forEach(btn => {
    btn.addEventListener('click', function() {
        const group = this.parentElement;
        group.querySelectorAll('.btn-option').forEach(b => b.classList.remove('active'));
        this.classList.add('active');
    });
});

// Main visualization function
async function visualizeConfig() {
    const yamlContent = yamlInput.value.trim();

    console.log('[DEBUG] visualizeConfig called');
    console.log('[DEBUG] YAML content length:', yamlContent.length);

    if (!yamlContent) {
        showError('Please enter some YAML config first');
        return;
    }

    // Show loading state
    visualizeBtn.textContent = 'Visualizing...';
    visualizeBtn.disabled = true;
    canvasContent.innerHTML = '<div class="loading"></div>';
    showStatus('Processing...', 'loading');

    try {
        console.log('[DEBUG] Sending request to:', `${API_BASE}/api/visualize`);
        const response = await fetch(`${API_BASE}/api/visualize`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ yaml_content: yamlContent }),
        });

        console.log('[DEBUG] Response status:', response.status);

        if (!response.ok) {
            const error = await response.json();
            console.error('[ERROR] API error:', error);
            throw new Error(error.detail || 'Failed to visualize config');
        }

        const data = await response.json();
        console.log('[DEBUG] Received data:', data);
        console.log('[DEBUG] Sections count:', data.sections.length);

        renderCanvas(data.sections);
        updateSectionCount(data.sections.length);

        // Success message
        console.log('✅ Visualization complete!');
        showStatus('✓ Success', 'success');
        setTimeout(() => hideStatus(), 3000);

    } catch (error) {
        console.error('[ERROR] Visualization failed:', error);
        showError(error.message);
        showStatus('✗ Failed', 'error');
        setTimeout(() => hideStatus(), 5000);
    } finally {
        visualizeBtn.textContent = 'Visualize Config';
        visualizeBtn.disabled = false;
    }
}

// Load TEJL example config
async function loadTejlConfig() {
    loadTejlBtn.textContent = 'Loading...';
    loadTejlBtn.disabled = true;

    try {
        const response = await fetch(`${API_BASE}/api/load-tejl`);

        if (!response.ok) {
            throw new Error('Failed to load TEJL config');
        }

        const data = await response.json();
        yamlInput.value = data.yaml_content;

        // Auto-visualize
        await visualizeConfig();

    } catch (error) {
        showError(error.message);
    } finally {
        loadTejlBtn.textContent = 'Load TEJL Example';
        loadTejlBtn.disabled = false;
    }
}

// Generate config with AI (Auto-spawns Claude CLI!)
async function generateConfig() {
    const prompt = aiPrompt.value.trim();

    console.log('[DEBUG] generateConfig called');
    console.log('[DEBUG] Prompt:', prompt);

    if (!prompt) {
        showError('Please describe your website first');
        return;
    }

    // Collect options
    const strictness = parseInt(document.querySelector('.btn-option.active[data-strictness]')?.dataset.strictness || '2');
    const isDemo = document.querySelector('.btn-option.active[data-demo]')?.dataset.demo === 'true';

    console.log('[DEBUG] Options:', { strictness, isDemo });

    // Show loading state
    generateBtn.textContent = '🤖 AI Generating...';
    generateBtn.disabled = true;
    yamlInput.value = '# AI is generating your config...\n# This should be fast since Claude is already loaded...';
    showStatus('AI Generating...', 'loading');

    try {
        console.log('[DEBUG] Sending request to /api/generate-config (spawns Claude)');
        const response = await fetch(`${API_BASE}/api/generate-config`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                prompt: prompt,
                strictness: strictness,
                is_demo: isDemo
            }),
        });

        console.log('[DEBUG] Response status:', response.status);

        if (!response.ok) {
            const error = await response.json();
            console.error('[ERROR] API error:', error);
            throw new Error(error.detail || 'Failed to generate config');
        }

        const data = await response.json();
        console.log('[DEBUG] Received generated config from Claude subprocess!');

        // Populate textarea with generated YAML
        yamlInput.value = data.yaml_content;

        // Auto-visualize
        await visualizeConfig();

        // Success message
        console.log('✅ Config generated by background Claude instance!');
        showStatus('✓ Generated!', 'success');
        setTimeout(() => hideStatus(), 3000);

    } catch (error) {
        console.error('[ERROR] Generation failed:', error);
        yamlInput.value = '# Generation failed\n# Error: ' + error.message + '\n\n# Check backend logs at /tmp/canvas_backend.log';
        showError(error.message);
        showStatus('✗ Failed', 'error');
        setTimeout(() => hideStatus(), 5000);
    } finally {
        generateBtn.textContent = '✨ Generate Config with AI';
        generateBtn.disabled = false;
    }
}

// Render canvas with sections
function renderCanvas(sections) {
    console.log('[DEBUG] renderCanvas called with', sections?.length, 'sections');

    if (!sections || sections.length === 0) {
        console.warn('[WARN] No sections to render');
        canvasContent.innerHTML = `
            <div class="empty-state">
                <p>No config sections detected</p>
                <p style="font-size: 0.9rem; color: #888;">Check browser console for details</p>
            </div>
        `;
        return;
    }

    canvasContent.innerHTML = '';

    sections.forEach((section, index) => {
        console.log(`[DEBUG] Rendering section ${index + 1}:`, section.title);
        const sectionElement = createSectionElement(section, index);
        canvasContent.appendChild(sectionElement);
    });

    console.log('✅ Rendered', sections.length, 'sections');

    // Reset view when new content is rendered
    resetCanvasView();
}

// Create a visual section element
function createSectionElement(section, index) {
    const div = document.createElement('div');
    div.className = 'config-section';
    div.style.borderColor = section.color;
    div.style.animationDelay = `${index * 0.1}s`;

    // Header
    const header = document.createElement('div');
    header.className = 'section-header';
    header.style.backgroundColor = section.color;

    const title = document.createElement('span');
    title.textContent = section.title;

    const fieldCountBadge = document.createElement('span');
    const fieldCount = countFields(section.fields);
    fieldCountBadge.textContent = `${fieldCount} fields`;
    fieldCountBadge.style.opacity = '0.8';
    fieldCountBadge.style.fontSize = '0.85rem';

    header.appendChild(title);
    header.appendChild(fieldCountBadge);

    // Content
    const content = document.createElement('div');
    content.className = 'section-content';
    content.innerHTML = renderFields(section.fields);

    div.appendChild(header);
    div.appendChild(content);

    return div;
}

// Count non-null fields
function countFields(fields) {
    let count = 0;
    for (const [key, value] of Object.entries(fields)) {
        if (value !== null && value !== undefined) {
            count++;
        }
    }
    return count;
}

// Render fields as HTML
function renderFields(fields) {
    let html = '';

    for (const [key, value] of Object.entries(fields)) {
        if (value === null || value === undefined) {
            continue;
        }

        html += '<div class="field-row">';
        html += `<div class="field-key">${escapeHtml(key)}:</div>`;
        html += `<div class="field-value">${renderFieldValue(value)}</div>`;
        html += '</div>';
    }

    return html || '<div class="field-row"><em>No fields to display</em></div>';
}

// Render field value based on type
function renderFieldValue(value) {
    if (value === null || value === undefined) {
        return '<em style="color: #666;">null</em>';
    }

    if (typeof value === 'object') {
        return `<div class="nested">${escapeHtml(JSON.stringify(value, null, 2))}</div>`;
    }

    if (typeof value === 'boolean') {
        return `<strong>${value}</strong>`;
    }

    return escapeHtml(String(value));
}

// Update section count badge
function updateSectionCount(count) {
    sectionCount.textContent = `${count} section${count !== 1 ? 's' : ''}`;
}

// Show error message
function showError(message) {
    canvasContent.innerHTML = `
        <div class="empty-state">
            <svg width="100" height="100" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                <circle cx="50" cy="50" r="40" stroke="#FF6B6B" stroke-width="4"/>
                <line x1="35" y1="35" x2="65" y2="65" stroke="#FF6B6B" stroke-width="4" stroke-linecap="round"/>
                <line x1="65" y1="35" x2="35" y2="65" stroke="#FF6B6B" stroke-width="4" stroke-linecap="round"/>
            </svg>
            <p style="color: #FF6B6B; font-weight: 600;">Error</p>
            <p>${escapeHtml(message)}</p>
        </div>
    `;
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Show status indicator
function showStatus(message, type) {
    if (statusIndicator) {
        statusIndicator.textContent = message;
        statusIndicator.className = `status-indicator ${type}`;
        statusIndicator.style.display = 'inline-block';
    }
}

// Hide status indicator
function hideStatus() {
    if (statusIndicator) {
        statusIndicator.style.display = 'none';
    }
}

// ============================================================================
// CANVAS ZOOM AND PAN FUNCTIONS
// ============================================================================

// Zoom the canvas
function zoomCanvas(delta, centerX = null, centerY = null) {
    const oldZoom = zoom;
    zoom = Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, zoom + delta));

    // If zoom at bounds, don't do anything
    if (zoom === oldZoom) return;

    // If center point provided (e.g., mouse position), zoom toward that point
    if (centerX !== null && centerY !== null) {
        const rect = canvasViewport.getBoundingClientRect();
        const relX = centerX - rect.left;
        const relY = centerY - rect.top;

        // Adjust pan to keep the point under cursor stationary
        panX = relX - (relX - panX) * (zoom / oldZoom);
        panY = relY - (relY - panY) * (zoom / oldZoom);
    }

    updateCanvasTransform();
}

// Handle mouse wheel for zooming
function handleWheel(e) {
    // Only zoom with Ctrl/Cmd key
    if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
        const delta = e.deltaY > 0 ? -ZOOM_STEP : ZOOM_STEP;
        zoomCanvas(delta, e.clientX, e.clientY);
    }
}

// Handle mouse down for panning
function handleMouseDown(e) {
    // Only pan with left mouse button
    if (e.button !== 0) return;

    isDragging = true;
    dragStartX = e.clientX - panX;
    dragStartY = e.clientY - panY;
    canvasContainer.classList.add('grabbing');
    e.preventDefault();
}

// Handle mouse move for panning
function handleMouseMove(e) {
    if (!isDragging) return;

    panX = e.clientX - dragStartX;
    panY = e.clientY - dragStartY;
    updateCanvasTransform();
}

// Handle mouse up to stop panning
function handleMouseUp() {
    isDragging = false;
    canvasContainer.classList.remove('grabbing');
}

// Reset canvas view to default
function resetCanvasView() {
    zoom = 1;
    panX = 0;
    panY = 0;
    updateCanvasTransform();
}

// Update canvas transform
function updateCanvasTransform() {
    canvasContent.style.transform = `translate(${panX}px, ${panY}px) scale(${zoom})`;
    zoomIndicator.textContent = `${Math.round(zoom * 100)}%`;
}

// Initial state
updateSectionCount(0);

// Check AI status on load
checkAIStatus();

// AI Status checker with simple spinner
async function checkAIStatus() {
    const statusBadge = document.createElement('div');
    statusBadge.id = 'ai-status-badge';
    statusBadge.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        width: 40px;
        height: 40px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 1000;
        transition: all 0.3s ease;
    `;
    document.body.appendChild(statusBadge);

    // Poll AI status
    const checkStatus = async () => {
        try {
            const response = await fetch(`${API_BASE}/ai-status`);
            const data = await response.json();

            if (data.ready) {
                // Green check mark
                statusBadge.innerHTML = '✓';
                statusBadge.style.background = '#10b981';
                statusBadge.style.color = 'white';
                statusBadge.style.fontSize = '24px';
                generateBtn.disabled = false;
            } else {
                // Spinning loader
                statusBadge.innerHTML = '<div class="spinner"></div>';
                statusBadge.style.background = '#f59e0b';
                generateBtn.disabled = true;

                // Keep checking
                setTimeout(checkStatus, 2000);
            }
        } catch (error) {
            // Red X
            statusBadge.innerHTML = '×';
            statusBadge.style.background = '#ef4444';
            statusBadge.style.color = 'white';
            statusBadge.style.fontSize = '24px';
            generateBtn.disabled = true;

            // Retry
            setTimeout(checkStatus, 5000);
        }
    };

    checkStatus();
}
