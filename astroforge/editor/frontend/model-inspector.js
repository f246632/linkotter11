/**
 * MODEL Inspector Frontend
 *
 * Provides browser-based interface for inspecting compiled MODEL files.
 * Supports both MessagePack and JSON formats.
 *
 * Features:
 * - File upload (drag & drop + file picker)
 * - Load MODEL from compilation job
 * - Browse pages with search/filter
 * - View page details (URLs, sections, JSON-LD, head tags)
 * - MessagePack decoding via msgpack-lite
 *
 * Architecture:
 * - Uses msgpack-lite library for MessagePack parsing
 * - Two-column layout: page list (left) + details (right)
 * - URL parameter support: ?job_id=xxx&format=yyy
 */

// =============================================================================
// STATE MANAGEMENT
// =============================================================================

let currentModel = null;
let filteredPages = [];
let selectedPage = null;
let currentFormat = 'unknown';

// =============================================================================
// INITIALIZATION
// =============================================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('MODEL Inspector UI initialized');
    setupEventListeners();
    checkURLParams();
});

// =============================================================================
// EVENT LISTENERS
// =============================================================================

function setupEventListeners() {
    // Upload button
    document.getElementById('upload-btn').addEventListener('click', () => {
        document.getElementById('file-input').click();
    });

    // File input
    document.getElementById('file-input').addEventListener('change', handleFileUpload);

    // Upload area (drag & drop)
    const uploadArea = document.getElementById('upload-area');
    uploadArea.addEventListener('click', () => {
        document.getElementById('file-input').click();
    });

    // Drag & drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileObject(files[0]);
        }
    });

    // Search input
    document.getElementById('search-input').addEventListener('input', handleSearch);

    // Toggle buttons
    document.getElementById('toggle-jsonld-btn').addEventListener('click', toggleJSONLD);
    document.getElementById('toggle-head-btn').addEventListener('click', toggleHead);
}

// =============================================================================
// URL PARAMETER HANDLING
// =============================================================================

/**
 * Check URL parameters for job_id
 */
async function checkURLParams() {
    const params = new URLSearchParams(window.location.search);
    const jobId = params.get('job_id');
    const format = params.get('format') || 'msgpack';

    if (jobId) {
        console.log(`Loading MODEL from job: ${jobId} (format: ${format})`);
        await loadModelFromJob(jobId, format);
    }
}

/**
 * Load MODEL from compilation job
 */
async function loadModelFromJob(jobId, format) {
    try {
        showLoading('Loading MODEL from compilation job...');

        const response = await fetch(`/api/model/download/${jobId}`);

        if (!response.ok) {
            throw new Error(`Failed to download MODEL: ${response.statusText}`);
        }

        const blob = await response.blob();
        currentFormat = format;

        await parseModelBlob(blob, format);

        hideLoading();

    } catch (error) {
        console.error('Error loading MODEL from job:', error);
        hideLoading();
        showError(`Failed to load MODEL: ${error.message}`);
    }
}

// =============================================================================
// FILE UPLOAD HANDLING
// =============================================================================

/**
 * Handle file upload from input
 */
async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    await handleFileObject(file);
}

/**
 * Handle file object (from input or drag & drop)
 */
async function handleFileObject(file) {
    console.log(`Processing file: ${file.name} (${file.size} bytes)`);

    try {
        showLoading('Parsing MODEL file...');

        // Detect format from filename
        let format = 'unknown';
        if (file.name.endsWith('.msgpack')) {
            format = 'msgpack';
        } else if (file.name.endsWith('.json')) {
            format = 'json';
        } else {
            // Try to detect from content
            format = 'msgpack'; // Default to msgpack
        }

        currentFormat = format;

        await parseModelBlob(file, format);

        hideLoading();

    } catch (error) {
        console.error('Error processing file:', error);
        hideLoading();
        showError(`Failed to parse MODEL: ${error.message}`);
    }
}

/**
 * Parse MODEL blob (MessagePack or JSON)
 */
async function parseModelBlob(blob, format) {
    try {
        if (format === 'json') {
            // JSON format
            const text = await blob.text();
            currentModel = JSON.parse(text);
        } else {
            // MessagePack format
            const arrayBuffer = await blob.arrayBuffer();
            const uint8Array = new Uint8Array(arrayBuffer);

            // Use msgpack-lite library
            if (typeof msgpack === 'undefined') {
                throw new Error('MessagePack library not loaded. Please refresh the page.');
            }

            currentModel = msgpack.decode(uint8Array);
        }

        console.log('MODEL parsed successfully:', currentModel);

        // Validate MODEL structure
        if (!currentModel || !currentModel.pages) {
            throw new Error('Invalid MODEL structure: missing "pages" field');
        }

        // Display MODEL
        displayModel();

    } catch (error) {
        console.error('Error parsing MODEL:', error);
        throw new Error(`Parse error: ${error.message}`);
    }
}

// =============================================================================
// MODEL DISPLAY
// =============================================================================

/**
 * Display parsed MODEL
 */
function displayModel() {
    console.log(`Displaying MODEL with ${currentModel.pages.length} pages`);

    // Hide upload area, show page list
    document.getElementById('upload-area').classList.add('hidden');
    document.getElementById('no-selection').classList.remove('hidden');
    document.getElementById('error-message').classList.add('hidden');

    // Update model info badge
    document.getElementById('model-info').classList.remove('hidden');
    document.getElementById('page-count-badge').textContent = `${currentModel.pages.length} pages`;
    document.getElementById('format-badge').textContent = currentFormat.toUpperCase();

    // Initialize filtered pages
    filteredPages = [...currentModel.pages];

    // Render page list
    renderPageList();

    // Update page count
    document.getElementById('page-count').textContent = currentModel.pages.length;
}

/**
 * Render page list
 */
function renderPageList() {
    const listElement = document.getElementById('pages-list');
    listElement.innerHTML = '';

    if (filteredPages.length === 0) {
        const li = document.createElement('li');
        li.textContent = 'No pages found';
        li.style.textAlign = 'center';
        li.style.color = 'var(--text-secondary)';
        listElement.appendChild(li);
        return;
    }

    filteredPages.forEach(page => {
        const li = document.createElement('li');
        li.className = 'page-item';
        li.textContent = page.page_id;
        li.dataset.pageId = page.page_id;
        li.addEventListener('click', () => selectPage(page));
        listElement.appendChild(li);
    });

    console.log(`Rendered ${filteredPages.length} pages`);
}

// =============================================================================
// PAGE SELECTION
// =============================================================================

/**
 * Select and display page
 */
function selectPage(page) {
    console.log(`Selected page: ${page.page_id}`);

    selectedPage = page;

    // Highlight in list
    document.querySelectorAll('.page-item').forEach(li => {
        li.classList.toggle('selected', li.dataset.pageId === page.page_id);
    });

    // Hide placeholders
    document.getElementById('no-selection').classList.add('hidden');
    document.getElementById('upload-area').classList.add('hidden');
    document.getElementById('error-message').classList.add('hidden');

    // Show page view
    document.getElementById('page-view').classList.remove('hidden');

    // Populate details
    document.getElementById('page-title').textContent = page.page_id;

    displayURLs(page.urls);
    displaySections(page.sections);
    displayJSONLD(page.jsonld);
    displayHead(page.head);

    // Reset toggle buttons
    document.getElementById('toggle-jsonld-btn').textContent = 'Show';
    document.getElementById('jsonld-display').classList.add('hidden');
    document.getElementById('toggle-head-btn').textContent = 'Show';
    document.getElementById('head-display').classList.add('hidden');
}

/**
 * Display URLs
 */
function displayURLs(urls) {
    const container = document.getElementById('urls-list');
    container.innerHTML = '';

    // Canonical URL
    const canonicalDiv = document.createElement('div');
    canonicalDiv.className = 'url-item';
    canonicalDiv.innerHTML = `<strong>Canonical:</strong><span>${urls.canonical}</span>`;
    container.appendChild(canonicalDiv);

    // Hreflang URLs
    if (urls.hreflang && urls.hreflang.length > 0) {
        urls.hreflang.forEach(hl => {
            const div = document.createElement('div');
            div.className = 'url-item';
            div.innerHTML = `<strong>${hl.lang}:</strong><span>${hl.url}</span>`;
            container.appendChild(div);
        });
    }
}

/**
 * Display sections
 */
function displaySections(sections) {
    const listElement = document.getElementById('sections-list');
    listElement.innerHTML = '';

    document.getElementById('section-count-badge').textContent = sections.length;

    sections.forEach((section, index) => {
        const li = document.createElement('li');
        li.className = 'section-item';

        let itemCountText = '';
        if (section.data && section.data.items && Array.isArray(section.data.items)) {
            itemCountText = `<span class="item-count">(${section.data.items.length} items)</span>`;
        }

        li.innerHTML = `<strong>${section.type}</strong>${itemCountText}`;
        listElement.appendChild(li);
    });
}

/**
 * Display JSON-LD schema
 */
function displayJSONLD(jsonld) {
    const display = document.getElementById('jsonld-display');
    display.textContent = JSON.stringify(jsonld, null, 2);
}

/**
 * Display head tags
 */
function displayHead(head) {
    const display = document.getElementById('head-display');
    display.textContent = JSON.stringify(head, null, 2);
}

/**
 * Toggle JSON-LD visibility
 */
function toggleJSONLD() {
    const display = document.getElementById('jsonld-display');
    const btn = document.getElementById('toggle-jsonld-btn');

    display.classList.toggle('hidden');
    btn.textContent = display.classList.contains('hidden') ? 'Show' : 'Hide';
}

/**
 * Toggle head tags visibility
 */
function toggleHead() {
    const display = document.getElementById('head-display');
    const btn = document.getElementById('toggle-head-btn');

    display.classList.toggle('hidden');
    btn.textContent = display.classList.contains('hidden') ? 'Show' : 'Hide';
}

// =============================================================================
// SEARCH / FILTER
// =============================================================================

/**
 * Handle search input
 */
function handleSearch(event) {
    const query = event.target.value.toLowerCase().trim();

    if (!query) {
        // No search query - show all pages
        filteredPages = [...currentModel.pages];
    } else {
        // Filter pages by page_id or canonical URL
        filteredPages = currentModel.pages.filter(page => {
            const pageIdMatch = page.page_id.toLowerCase().includes(query);
            const urlMatch = page.urls.canonical.toLowerCase().includes(query);
            return pageIdMatch || urlMatch;
        });
    }

    // Update page count
    document.getElementById('page-count').textContent = filteredPages.length;

    // Re-render page list
    renderPageList();

    console.log(`Search: "${query}" - ${filteredPages.length} results`);
}

// =============================================================================
// UI HELPERS
// =============================================================================

/**
 * Show loading state
 */
function showLoading(message) {
    const uploadArea = document.getElementById('upload-area');
    uploadArea.innerHTML = `
        <div class="loading-spinner" style="margin: 0 auto 16px;"></div>
        <h2>${message}</h2>
    `;
}

/**
 * Hide loading state
 */
function hideLoading() {
    const uploadArea = document.getElementById('upload-area');
    uploadArea.innerHTML = `
        <div class="upload-icon">📁</div>
        <h2>Upload MODEL File</h2>
        <p style="color: var(--text-secondary); margin-top: 8px;">
            Click to browse or drag & drop a MODEL file (.msgpack or .json)
        </p>
    `;
}

/**
 * Show error message
 */
function showError(message) {
    const errorPanel = document.getElementById('error-message');
    const errorText = document.getElementById('error-text');

    errorText.textContent = message;
    errorPanel.classList.remove('hidden');

    // Hide other panels
    document.getElementById('upload-area').classList.add('hidden');
    document.getElementById('no-selection').classList.add('hidden');
    document.getElementById('page-view').classList.add('hidden');

    console.error('Error:', message);
}

// =============================================================================
// UTILITY FUNCTIONS
// =============================================================================

/**
 * Format bytes to human-readable size
 */
function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}
