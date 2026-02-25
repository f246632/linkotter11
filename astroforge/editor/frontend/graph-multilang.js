// editor/frontend/graph-multilang.js (Multilingual view with language toggles)

const API_BASE = window.location.origin;

// DOM Elements
const sitePrompt = document.getElementById('site-prompt');
const generateSiteBtn = document.getElementById('generate-site-btn');
const btnOptions = document.querySelectorAll('.btn-option');
const graphCanvas = document.getElementById('graph-canvas');
const graphViewport = document.getElementById('graph-viewport');
const graphContent = document.getElementById('graph-content');
const graphZoomInBtn = document.getElementById('graph-zoom-in');
const graphZoomOutBtn = document.getElementById('graph-zoom-out');
const graphResetViewBtn = document.getElementById('graph-reset-view');
const graphZoomIndicator = document.getElementById('graph-zoom-indicator');
const statusBadge = document.getElementById('status-badge');
const aiStatus = document.getElementById('ai-status');

// New elements for loading existing projects
const modeGenerateBtn = document.getElementById('mode-generate');
const modeLoadBtn = document.getElementById('mode-load');
const generateModeContent = document.getElementById('generate-mode-content');
const loadModeContent = document.getElementById('load-mode-content');
const folderInput = document.getElementById('folder-input');
const selectFolderBtn = document.getElementById('select-folder-btn');
const selectedFolderName = document.getElementById('selected-folder-name');
const folderInfo = document.getElementById('folder-info');
const loadedFolderPath = document.getElementById('loaded-folder-path');
const loadedFileCount = document.getElementById('loaded-file-count');
const modifyPrompt = document.getElementById('modify-prompt');
const fileSelect = document.getElementById('file-select');
const modifyConfigBtn = document.getElementById('modify-config-btn');

// Validation elements
const validateBtn = document.getElementById('validate-btn');
const validationResultsBtn = document.getElementById('validation-results-btn');
const validationModal = document.getElementById('validation-modal');
const closeModalBtn = document.getElementById('close-modal-btn');
const closeModalFooterBtn = document.getElementById('close-modal-footer-btn');
const copyValidationBtn = document.getElementById('copy-validation-btn');
const validationSummary = document.getElementById('validation-summary');
const validationLog = document.getElementById('validation-log');

// State
let currentSite = null;
let currentProject = null;
let loadedFiles = null; // Store loaded files in memory
let isGenerating = false;
let validationResults = null; // Store last validation results
let currentFolderPath = null; // Store current folder path for validation
let availableLanguages = []; // All languages in the project
let defaultLanguage = null; // Default language (always shown first)
let aiStatusReady = false; // Track AI system readiness

// Graph Canvas Zoom and Pan State
let graphZoom = 1;
let graphPanX = 0;
let graphPanY = 0;
let graphIsDragging = false;
let graphDragStartX = 0;
let graphDragStartY = 0;

const GRAPH_MIN_ZOOM = 0.25;
const GRAPH_MAX_ZOOM = 3;
const GRAPH_ZOOM_STEP = 0.1;

// Event Listeners
generateSiteBtn.addEventListener('click', generateSite);
selectFolderBtn.addEventListener('click', () => folderInput.click());
folderInput.addEventListener('change', handleFolderSelection);
modifyConfigBtn.addEventListener('click', modifyConfigInMemory);

// Graph Canvas Pan and Zoom Event Listeners
graphZoomInBtn.addEventListener('click', () => zoomGraphCanvas(GRAPH_ZOOM_STEP));
graphZoomOutBtn.addEventListener('click', () => zoomGraphCanvas(-GRAPH_ZOOM_STEP));
graphResetViewBtn.addEventListener('click', resetGraphView);
graphViewport.addEventListener('wheel', handleGraphWheel, { passive: false });
graphViewport.addEventListener('mousedown', handleGraphMouseDown);
graphViewport.addEventListener('mousemove', handleGraphMouseMove);
graphViewport.addEventListener('mouseup', handleGraphMouseUp);
graphViewport.addEventListener('mouseleave', handleGraphMouseUp);

// Validation event listeners
validateBtn.addEventListener('click', validateConfig);
validationResultsBtn.addEventListener('click', showValidationModal);
closeModalBtn.addEventListener('click', closeValidationModal);
closeModalFooterBtn.addEventListener('click', closeValidationModal);
copyValidationBtn.addEventListener('click', copyValidationResults);
validationModal.addEventListener('click', (e) => {
    // Close modal when clicking overlay
    if (e.target === validationModal || e.target.classList.contains('modal-overlay')) {
        closeValidationModal();
    }
});

// Mode switching
modeGenerateBtn.addEventListener('click', () => switchMode('generate'));
modeLoadBtn.addEventListener('click', () => switchMode('load'));

// Button group toggle
btnOptions.forEach(btn => {
    btn.addEventListener('click', function() {
        const group = this.parentElement;
        group.querySelectorAll('.btn-option').forEach(b => b.classList.remove('active'));
        this.classList.add('active');
    });
});

// File select change - enable modify button when a file is selected OR "entire_site"
fileSelect.addEventListener('change', () => {
    const hasTarget = fileSelect.value !== '' && fileSelect.value !== 'loading';
    modifyConfigBtn.disabled = !hasTarget || !modifyPrompt.value.trim();
});

// Modify prompt change - enable modify button when text is entered
modifyPrompt.addEventListener('input', () => {
    const hasTarget = fileSelect.value !== '' && fileSelect.value !== 'loading';
    modifyConfigBtn.disabled = !hasTarget || !modifyPrompt.value.trim();
});

// Parse URL parameters (for language-filtered views)
const urlParams = new URLSearchParams(window.location.search);
const isLanguageFiltered = urlParams.has('project') && urlParams.has('lang');
const filterProjectId = urlParams.get('project');
const filterLang = urlParams.get('lang');

// Check AI status on load
checkAIStatus();

// Show back button if language-filtered
if (isLanguageFiltered) {
    const backBtn = document.getElementById('back-to-isometric-btn');
    const subtitle = document.getElementById('header-subtitle');

    if (backBtn) {
        backBtn.style.display = 'block';
        backBtn.addEventListener('click', () => {
            window.location.href = `/isometric?project=${encodeURIComponent(filterProjectId)}`;
        });
    }

    if (subtitle) {
        subtitle.textContent = `Language: ${filterLang.toUpperCase()}`;
    }
}

// Main function: Generate entire site
async function generateSite() {
    const prompt = sitePrompt.value.trim();

    if (!prompt) {
        showError('Please describe your website first');
        return;
    }

    if (isGenerating) {
        return;
    }

    // Collect options
    const strictness = parseInt(document.querySelector('.btn-option.active[data-strictness]')?.dataset.strictness || '2');
    const isDemo = document.querySelector('.btn-option.active[data-demo]')?.dataset.demo === 'true';

    console.log('[SITE BUILDER] Starting generation with:', { prompt, strictness, isDemo });

    isGenerating = true;
    generateSiteBtn.disabled = true;
    generateSiteBtn.textContent = '🤖 AI Generating Site...';
    setStatus('generating', 'Generating site structure...');
    showProgressLog();

    try {
        logProgress('📤 Sending request to AI...');

        const response = await fetch(`${API_BASE}/api/generate-site`, {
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

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate site');
        }

        const data = await response.json();
        console.log('[SITE BUILDER] Received site data:', data);

        logProgress('✅ Site structure generated!');
        currentSite = data.site;

        // Visualize the site with hierarchy
        visualizeSiteWithHierarchy(data.site);

        setStatus('complete', `Complete: ${data.site.components.length} components`);
        logProgress(`📊 Total components: ${data.site.components.length}`);
        showToast(`Site generated successfully (${data.site.components.length} components)`, 'success', 4000);

    } catch (error) {
        console.error('[ERROR] Generation failed:', error);
        setStatus('error', 'Generation failed');
        logProgress(`❌ Error: ${error.message}`);
        showError(error.message);
        showToast(`Generation failed: ${error.message}`, 'error', 5000);
    } finally {
        isGenerating = false;
        generateSiteBtn.disabled = false;
        generateSiteBtn.textContent = '✨ Generate Site';
    }
}

// Visualize site structure - horizontal scrollable layout with full data
function visualizeSite(site) {
    console.log('[VISUALIZE] Rendering site:', site);

    graphContent.innerHTML = '';

    if (!site || !site.components || site.components.length === 0) {
        showEmptyState();
        return;
    }

    const { components } = site;

    // Find components
    const configComponent = components.find(c => c.type === 'config');
    const pageComponents = components.filter(c => c.type === 'page');
    const collectionComponents = components.filter(c => c.type === 'collection');

    // Layout constants
    const startX = 50;
    const startY = 50;
    const nodeWidth = 400;
    const horizontalGap = 50;
    const verticalGap = 50;

    let currentX = startX;
    let currentY = startY;

    // 1. Draw Global Config at top-left
    if (configComponent) {
        const configNode = createNode(configComponent, currentX, currentY);
        graphContent.appendChild(configNode);

        // Move down for pages row
        currentY += configNode.offsetHeight + verticalGap;
    }

    // 2. Draw ALL Pages in horizontal row (full vertical height, scrollable)
    currentX = startX; // Reset X for pages row
    const pagesY = currentY; // All pages at same Y position

    pageComponents.forEach((page, index) => {
        const x = currentX;
        const y = pagesY;

        const pageNode = createNode(page, x, y);
        graphContent.appendChild(pageNode);

        // Move X for next page
        currentX += nodeWidth + horizontalGap;
    });

    // Set canvas min-width to accommodate all pages in horizontal row
    const totalWidth = currentX + 50; // Add padding at end
    graphCanvas.style.minWidth = `${totalWidth}px`;

    // Update currentY for collections (if any)
    // Collections will go in a separate row below pages
    if (pageComponents.length > 0) {
        // Pages can be any height, so we don't know the exact bottom
        // Just add a reasonable gap
        currentY = pagesY + 800; // Estimate for now
    }

    // 3. Draw Collections in horizontal row below pages (if any)
    if (collectionComponents.length > 0) {
        currentX = startX; // Reset X for collections row
        collectionComponents.forEach((collection, index) => {
            const x = currentX;
            const y = currentY;

            const collectionNode = createNode(collection, x, y);
            graphContent.appendChild(collectionNode);

            currentX += nodeWidth + horizontalGap;
        });

        // Update canvas width if collections row is wider
        const collectionsWidth = currentX + 50;
        if (collectionsWidth > parseInt(graphCanvas.style.minWidth)) {
            graphCanvas.style.minWidth = `${collectionsWidth}px`;
        }
    }

    logProgress(`✅ Visualized ${components.length} components in horizontal scrollable layout`);
}

// Visualize site with proper categorization and URL depth
function visualizeSiteWithHierarchy(site) {
    console.log('[VISUALIZE HIERARCHY] Rendering site:', site);

    graphContent.innerHTML = '';

    if (!site || !site.components || site.components.length === 0) {
        showEmptyState();
        return;
    }

    const { components } = site;

    // Extract languages from config
    const configComponent = components.find(c => c.page_category === 'config' || c.type === 'config');
    if (configComponent && configComponent.languages) {
        availableLanguages = configComponent.languages.map(lang =>
            typeof lang === 'string' ? { code: lang, name: lang } : lang
        );
        defaultLanguage = configComponent.default_language || availableLanguages[0]?.code || 'en';
    }

    // Group components by category AND level
    const categories = {
        config: components.filter(c => c.page_category === 'config'),
        regular_pages: {},  // Will be grouped by level
        collection_index: components.filter(c => c.page_category === 'collection_index'),
        collection_content: components.filter(c => c.page_category === 'collection_content')
    };

    // Group regular pages by URL depth level (L0, L1, L2, L3, etc.)
    components.filter(c => c.page_category === 'regular_page').forEach(page => {
        const level = page.level || 1;
        if (!categories.regular_pages[level]) {
            categories.regular_pages[level] = [];
        }
        categories.regular_pages[level].push(page);
    });

    console.log('[VISUALIZE HIERARCHY] Categorized:', {
        config: categories.config.length,
        regular_pages_by_level: Object.keys(categories.regular_pages).map(l => `L${l}: ${categories.regular_pages[l].length}`).join(', '),
        collection_indices: categories.collection_index.length,
        collection_content: categories.collection_content.length
    });

    // Layout constants
    const startX = 50;
    const startY = 50;
    const nodeWidth = 400;
    const horizontalGap = 50;
    const verticalGap = 100;

    let currentY = startY;
    let maxWidth = 0;

    // Helper function to render a category section
    function renderCategory(label, items, color = '#667eea') {
        if (items.length === 0) return;

        // Add section label
        const labelEl = document.createElement('div');
        labelEl.style.cssText = `
            position: absolute;
            left: ${startX}px;
            top: ${currentY}px;
            font-size: 0.85rem;
            font-weight: 700;
            color: ${color};
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
        `;
        labelEl.textContent = label;
        graphContent.appendChild(labelEl);

        currentY += 30;  // Space for label

        // Render items horizontally
        let currentX = startX;
        const sectionStartY = currentY;
        let maxHeightInSection = 0;

        items.forEach((item) => {
            const node = createNode(item, currentX, sectionStartY);
            graphContent.appendChild(node);

            // Track max height in this section
            const nodeHeight = node.offsetHeight || 200;
            maxHeightInSection = Math.max(maxHeightInSection, nodeHeight);

            // Move X for next component
            currentX += nodeWidth + horizontalGap;
        });

        // Update max width for horizontal scrolling
        maxWidth = Math.max(maxWidth, currentX + 50);

        // Move Y for next section
        currentY = sectionStartY + maxHeightInSection + verticalGap;
    }

    // Render each category in order
    // 1. Site Config (L0)
    renderCategory('🔧 SITE CONFIG', categories.config, '#667eea');

    // 2. Regular Pages by URL Depth (L0/L1/L2/L3...)
    const sortedLevels = Object.keys(categories.regular_pages).sort((a, b) => parseInt(a) - parseInt(b));
    sortedLevels.forEach(level => {
        const levelNum = parseInt(level);
        const levelLabel = levelNum === 0 ? 'L0: Home (/)' : `L${levelNum}: Pages (depth ${levelNum})`;
        renderCategory(`📄 ${levelLabel}`, categories.regular_pages[level], '#48bb78');
    });

    // 3. Collection Index Pages (pages that define collections)
    renderCategory('📚 COLLECTION INDICES (pages with collection_type)', categories.collection_index, '#ed8936');

    // 4. Collection Content Pages (individual items - FLATTENED to L1)
    renderCategory('📝 COLLECTION CONTENT (individual items at L1)', categories.collection_content, '#f56565');

    // Set canvas dimensions for horizontal scrolling
    graphCanvas.style.minWidth = `${maxWidth}px`;
    graphCanvas.style.minHeight = `${currentY}px`;

    // Enable horizontal scrolling
    graphCanvas.style.overflowX = 'auto';
    graphCanvas.style.overflowY = 'auto';

    logProgress(`✅ Visualized ${components.length} components: ${categories.config.length} config, ${Object.values(categories.regular_pages).flat().length} pages, ${categories.collection_index.length} collection indices, ${categories.collection_content.length} content items`);
}

// Connection lines removed - simple layout without connections

/**
 * Recursively render a field value with expand/collapse for complex types
 * Replaces JSON.stringify() with proper interactive rendering
 *
 * @param {string} key - Field name
 * @param {any} value - Field value (primitive, array, object, null)
 * @param {number} depth - Current nesting depth (for indentation)
 * @param {boolean} startCollapsed - Whether complex types start collapsed
 * @param {Set} seen - Set of seen objects (circular reference detection)
 * @returns {HTMLElement} - Rendered field element with expand/collapse
 */
function renderFieldValue(key, value, depth = 0, startCollapsed = true, seen = new Set()) {
    const container = document.createElement('div');
    container.style.cssText = `
        margin: 2px 0;
        padding-left: ${depth * 20}px;
        font-size: 0.85rem;
    `;

    // Handle null and undefined
    if (value === null || value === undefined) {
        container.innerHTML = `
            <span style="font-weight: 600; color: #2d3748;">${key}:</span>
            <span style="color: #A0AEC0; font-style: italic; margin-left: 8px;">${value === null ? 'null' : 'undefined'}</span>
        `;
        return container;
    }

    // Handle primitive types (string, number, boolean)
    if (typeof value !== 'object') {
        let displayValue;
        let displayStyle = 'color: #4a5568; margin-left: 8px; word-break: break-word;';

        // Handle empty strings with visible placeholder
        if (typeof value === 'string' && value === '') {
            displayValue = '(empty)';
            displayStyle = 'color: #A0AEC0; font-style: italic; margin-left: 8px;';
        }
        // Handle long strings with truncation
        else if (typeof value === 'string' && value.length > 100) {
            displayValue = escapeHtml(value.substring(0, 100)) + '...';
        }
        // Handle all other values
        else {
            displayValue = escapeHtml(String(value));
        }

        const keyEscaped = escapeHtml(key);
        container.innerHTML = `
            <span style="font-weight: 600; color: #2d3748;">${keyEscaped}:</span>
            <span style="${displayStyle}">${displayValue}</span>
        `;
        return container;
    }

    // Circular reference detection
    if (seen.has(value)) {
        container.innerHTML = `
            <span style="font-weight: 600; color: #2d3748;">${key}:</span>
            <span style="color: #e74c3c; font-style: italic; margin-left: 8px;">[Circular Reference]</span>
        `;
        return container;
    }

    // Add to seen set for circular detection
    const newSeen = new Set(seen);
    newSeen.add(value);

    // Handle arrays
    if (Array.isArray(value)) {
        const headerRow = document.createElement('div');
        headerRow.style.cssText = `
            display: flex;
            align-items: center;
            gap: 8px;
            cursor: pointer;
            user-select: none;
        `;

        const toggleIcon = document.createElement('span');
        toggleIcon.style.cssText = `
            color: #667eea;
            font-size: 0.75rem;
            transition: transform 0.2s;
        `;
        toggleIcon.textContent = startCollapsed ? '▶' : '▼';

        const label = document.createElement('span');
        label.style.cssText = `
            font-weight: 600;
            color: #2d3748;
        `;
        label.textContent = key;

        const badge = document.createElement('span');
        badge.style.cssText = `
            font-size: 0.75rem;
            padding: 2px 6px;
            border-radius: 3px;
            background: rgba(52, 152, 219, 0.15);
            color: #3498db;
            font-weight: 500;
        `;
        badge.textContent = `[Array: ${value.length} items]`;

        headerRow.appendChild(toggleIcon);
        headerRow.appendChild(label);
        headerRow.appendChild(badge);
        container.appendChild(headerRow);

        // Content container
        const contentContainer = document.createElement('div');
        contentContainer.style.cssText = `
            margin-top: 4px;
            padding-left: 12px;
            border-left: 2px solid rgba(52, 152, 219, 0.3);
            overflow: hidden;
            transition: max-height 0.3s ease;
            ${startCollapsed ? 'max-height: 0;' : 'max-height: 5000px;'}
        `;

        // Lazy render: only render when expanded
        let isExpanded = !startCollapsed;
        let rendered = false;

        const renderContent = () => {
            if (rendered) return;
            rendered = true;

            value.forEach((item, index) => {
                const itemElement = renderFieldValue(`[${index}]`, item, depth + 1, true, newSeen);
                contentContainer.appendChild(itemElement);
            });
        };

        if (!startCollapsed) {
            renderContent();
        }

        // Toggle handler
        headerRow.addEventListener('click', (e) => {
            e.stopPropagation();
            isExpanded = !isExpanded;

            if (isExpanded) {
                toggleIcon.textContent = '▼';
                toggleIcon.style.transform = 'rotate(0deg)';
                contentContainer.style.maxHeight = '5000px';
                renderContent(); // Lazy render on first expand
            } else {
                toggleIcon.textContent = '▶';
                toggleIcon.style.transform = 'rotate(-90deg)';
                contentContainer.style.maxHeight = '0';
            }
        });

        container.appendChild(contentContainer);
        return container;
    }

    // Handle objects
    const keys = Object.keys(value);

    const headerRow = document.createElement('div');
    headerRow.style.cssText = `
        display: flex;
        align-items: center;
        gap: 8px;
        cursor: pointer;
        user-select: none;
    `;

    const toggleIcon = document.createElement('span');
    toggleIcon.style.cssText = `
        color: #9b59b6;
        font-size: 0.75rem;
        transition: transform 0.2s;
    `;
    toggleIcon.textContent = startCollapsed ? '▶' : '▼';

    const label = document.createElement('span');
    label.style.cssText = `
        font-weight: 600;
        color: #2d3748;
    `;
    label.textContent = key;

    const badge = document.createElement('span');
    badge.style.cssText = `
        font-size: 0.75rem;
        padding: 2px 6px;
        border-radius: 3px;
        background: rgba(155, 89, 182, 0.15);
        color: #9b59b6;
        font-weight: 500;
    `;
    badge.textContent = `{Object: ${keys.length} keys}`;

    headerRow.appendChild(toggleIcon);
    headerRow.appendChild(label);
    headerRow.appendChild(badge);
    container.appendChild(headerRow);

    // Content container
    const contentContainer = document.createElement('div');
    contentContainer.style.cssText = `
        margin-top: 4px;
        padding-left: 12px;
        border-left: 2px solid rgba(155, 89, 182, 0.3);
        overflow: hidden;
        transition: max-height 0.3s ease;
        ${startCollapsed ? 'max-height: 0;' : 'max-height: 5000px;'}
    `;

    // Lazy render
    let isExpanded = !startCollapsed;
    let rendered = false;

    const renderContent = () => {
        if (rendered) return;
        rendered = true;

        // Warn about deep nesting
        if (depth > 8) {
            const warning = document.createElement('div');
            warning.style.cssText = `
                font-size: 0.75rem;
                color: #e67e22;
                font-style: italic;
                margin-bottom: 4px;
            `;
            warning.textContent = '⚠️ Deep nesting detected';
            contentContainer.appendChild(warning);
        }

        keys.forEach(objKey => {
            const itemElement = renderFieldValue(objKey, value[objKey], depth + 1, true, newSeen);
            contentContainer.appendChild(itemElement);
        });
    };

    if (!startCollapsed) {
        renderContent();
    }

    // Toggle handler
    headerRow.addEventListener('click', (e) => {
        e.stopPropagation();
        isExpanded = !isExpanded;

        if (isExpanded) {
            toggleIcon.textContent = '▼';
            toggleIcon.style.transform = 'rotate(0deg)';
            contentContainer.style.maxHeight = '5000px';
            renderContent(); // Lazy render on first expand
        } else {
            toggleIcon.textContent = '▶';
            toggleIcon.style.transform = 'rotate(-90deg)';
            contentContainer.style.maxHeight = '0';
        }
    });

    container.appendChild(contentContainer);
    return container;
}

// Create visual node with full data displayed (like config-canvas)
function createNode(component, x, y) {
    const node = document.createElement('div');
    node.className = `site-node ${component.type}`;
    node.style.left = `${x}px`;
    node.style.top = `${y}px`;
    node.style.position = 'absolute';

    // Store language info for reference
    if (component.languages && Array.isArray(component.languages)) {
        const langCodes = component.languages.map(lang =>
            typeof lang === 'string' ? lang : lang.code
        );
        node.dataset.languages = langCodes.join(',');
    }

    // Header
    const header = document.createElement('div');
    header.className = 'node-header';

    const title = document.createElement('div');
    title.className = 'node-title';
    title.textContent = component.name || component.id;

    const type = document.createElement('div');
    type.className = 'node-type';
    type.textContent = component.type.toUpperCase();

    header.appendChild(title);
    header.appendChild(type);

    // Body: Show full internal structure as colored sections (EXPANDED)
    const body = document.createElement('div');
    body.className = 'node-body';

    if (component.structure && component.structure.sections) {
        // Group sections by language (extracted from section ID suffix like "hero-hr" or "hero-en")
        const sectionsByLang = {};
        component.structure.sections.forEach(section => {
            // Extract language from section ID (e.g., "hero-hr" -> "hr", "seo-en" -> "en")
            let lang = defaultLanguage || 'unknown';
            if (section.id) {
                const match = section.id.match(/-([a-z]{2})$/); // Match language code at end of ID
                if (match) {
                    lang = match[1];
                }
            }
            if (!sectionsByLang[lang]) {
                sectionsByLang[lang] = [];
            }
            sectionsByLang[lang].push(section);
        });

        // Render default language sections first (always visible)
        if (sectionsByLang[defaultLanguage]) {
            sectionsByLang[defaultLanguage].forEach(section => {
                const sectionEl = createSectionBlock(section, false);
                body.appendChild(sectionEl);
            });
        }

        // Render alternative language sections behind dropdowns
        Object.keys(sectionsByLang).forEach(lang => {
            if (lang === defaultLanguage) return; // Skip default, already shown

            const langName = availableLanguages.find(l => l.code === lang)?.name || lang;
            const langSections = sectionsByLang[lang];

            // Create collapsible container for this language
            const langContainer = document.createElement('div');
            langContainer.style.cssText = `
                margin: 8px 0;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                background: #f7fafc;
            `;

            // Language header (clickable to expand/collapse)
            const langHeader = document.createElement('div');
            langHeader.style.cssText = `
                padding: 8px 12px;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: space-between;
                font-weight: 600;
                font-size: 0.875rem;
                color: #4a5568;
                user-select: none;
            `;
            langHeader.innerHTML = `
                <span>🌐 ${langName} (${langSections.length} sections)</span>
                <span class="toggle-icon" style="transition: transform 0.2s;">▼</span>
            `;

            // Sections container (collapsed by default)
            const sectionsContainer = document.createElement('div');
            sectionsContainer.style.cssText = `
                max-height: 0;
                overflow: hidden;
                transition: max-height 0.3s ease-out;
            `;

            const sectionsInner = document.createElement('div');
            sectionsInner.style.padding = '8px';
            langSections.forEach(section => {
                const sectionEl = createSectionBlock(section, false);
                sectionsInner.appendChild(sectionEl);
            });
            sectionsContainer.appendChild(sectionsInner);

            // Toggle functionality
            let isExpanded = false;
            langHeader.addEventListener('click', () => {
                isExpanded = !isExpanded;
                const toggleIcon = langHeader.querySelector('.toggle-icon');
                if (isExpanded) {
                    sectionsContainer.style.maxHeight = sectionsContainer.scrollHeight + 'px';
                    toggleIcon.style.transform = 'rotate(180deg)';
                } else {
                    sectionsContainer.style.maxHeight = '0';
                    toggleIcon.style.transform = 'rotate(0deg)';
                }
            });

            langContainer.appendChild(langHeader);
            langContainer.appendChild(sectionsContainer);
            body.appendChild(langContainer);
        });
    } else {
        // Fallback: show basic info
        const meta = document.createElement('div');
        meta.className = 'node-meta';

        if (component.type === 'config') {
            meta.textContent = `${component.languages?.length || 0} languages`;
        } else if (component.type === 'page') {
            meta.textContent = component.path || '/';
        } else if (component.type === 'collection') {
            meta.textContent = `${component.item_count || 0} items`;
        }

        body.appendChild(meta);
    }

    node.appendChild(header);
    node.appendChild(body);

    return node;
}

// Create colored section block (like config-canvas)
function createSectionBlock(section, collapsed = false) {
    const sectionEl = document.createElement('div');
    sectionEl.style.cssText = `
        margin: 4px 0;
        border-left: 4px solid ${section.color};
        padding: ${collapsed ? '6px 8px' : '12px'};
        background: ${section.color}15;
        border-radius: 4px;
    `;

    // Title row with section type badge
    const titleRow = document.createElement('div');
    titleRow.style.cssText = `
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: ${collapsed ? '3px' : '8px'};
    `;

    const sectionTitle = document.createElement('div');
    sectionTitle.style.cssText = `
        font-size: ${collapsed ? '0.75rem' : '0.9rem'};
        font-weight: 600;
        color: ${section.color};
    `;
    sectionTitle.textContent = section.title;

    titleRow.appendChild(sectionTitle);

    // Add section type badge if available
    if (section.type) {
        const typeBadge = document.createElement('span');
        typeBadge.style.cssText = `
            font-size: 0.65rem;
            padding: 2px 6px;
            background: ${section.color}30;
            color: ${section.color};
            border-radius: 3px;
            font-weight: 600;
        `;
        typeBadge.textContent = section.type;
        titleRow.appendChild(typeBadge);
    }

    sectionEl.appendChild(titleRow);

    if (collapsed) {
        // Collapsed view: just show field count
        const fieldCount = document.createElement('div');
        fieldCount.style.cssText = `
            font-size: 0.7rem;
            color: #718096;
        `;
        const count = Object.keys(section.fields || {}).filter(k => section.fields[k] !== null && section.fields[k] !== undefined).length;
        fieldCount.textContent = `${count} fields`;
        sectionEl.appendChild(fieldCount);
    } else {
        // Expanded view: show all fields with recursive rendering (WO-032: Enhanced visualization)
        const fields = section.fields || {};
        for (const [key, value] of Object.entries(fields)) {
            // Use recursive renderer for 100% field coverage
            const fieldElement = renderFieldValue(key, value, 0, true);
            sectionEl.appendChild(fieldElement);
        }

        // Add section-level metadata (tags, salesFunnelId) - ADR-011
        if (section.tags || section.salesFunnelId) {
            const metadataContainer = document.createElement('div');
            metadataContainer.style.cssText = `
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid ${section.color}30;
                display: flex;
                flex-wrap: wrap;
                gap: 4px;
            `;

            // Section-level tags
            if (section.tags && section.tags.length > 0) {
                section.tags.forEach(tag => {
                    const tagBadge = document.createElement('span');
                    tagBadge.style.cssText = `
                        display: inline-block;
                        padding: 2px 8px;
                        border-radius: 12px;
                        font-size: 0.7rem;
                        font-weight: 500;
                        background: rgba(52, 152, 219, 0.2);
                        color: #3498db;
                        border: 1px solid #3498db;
                    `;
                    tagBadge.textContent = tag;
                    metadataContainer.appendChild(tagBadge);
                });
            }

            // Section-level sales funnel
            if (section.salesFunnelId) {
                const funnelBadge = document.createElement('span');
                funnelBadge.style.cssText = `
                    display: inline-block;
                    padding: 2px 8px;
                    border-radius: 12px;
                    font-size: 0.7rem;
                    font-weight: 500;
                    background: rgba(241, 196, 15, 0.2);
                    color: #f1c40f;
                    border: 1px solid #f1c40f;
                `;
                // Combine ID and level if available
                let funnelText = `🎯 ${section.salesFunnelId}`;
                if (section.salesFunnelLevel) {
                    funnelText += ` (${section.salesFunnelLevel})`;
                }
                funnelBadge.textContent = funnelText;

                // Add ARIA label for accessibility
                const ariaLabel = section.salesFunnelLevel
                    ? `Sales funnel: ${section.salesFunnelId}, Stage: ${section.salesFunnelLevel}`
                    : `Sales funnel: ${section.salesFunnelId}`;
                funnelBadge.setAttribute('aria-label', ariaLabel);

                metadataContainer.appendChild(funnelBadge);
            }

            sectionEl.appendChild(metadataContainer);
        }

        // Add structured data badges if available
        if (section.structured_data && section.structured_data.length > 0) {
            const sdContainer = document.createElement('div');
            sdContainer.style.cssText = `
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid ${section.color}30;
            `;

            const sdTitle = document.createElement('div');
            sdTitle.style.cssText = `
                font-size: 0.7rem;
                font-weight: 600;
                color: #718096;
                margin-bottom: 4px;
            `;
            sdTitle.textContent = '✓ Provides Structured Data:';
            sdContainer.appendChild(sdTitle);

            section.structured_data.forEach(sdType => {
                const badge = document.createElement('div');
                badge.style.cssText = `
                    display: inline-block;
                    font-size: 0.7rem;
                    padding: 3px 8px;
                    margin: 2px 4px 2px 0;
                    background: #48bb7820;
                    color: #2F855A;
                    border-radius: 4px;
                    border: 1px solid #48bb7840;
                `;
                badge.textContent = sdType;
                sdContainer.appendChild(badge);
            });

            sectionEl.appendChild(sdContainer);
        } else if (section.type && section.type !== 'page_meta') {
            // Show "No structured data" for page sections
            const noSD = document.createElement('div');
            noSD.style.cssText = `
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid ${section.color}30;
                font-size: 0.7rem;
                color: #A0AEC0;
            `;
            noSD.textContent = '○ No structured data';
            sectionEl.appendChild(noSD);
        }

        // Add component-level visualization (ADR-011: Three-level hierarchy)
        if (section.components && section.components.length > 0) {
            const componentContainer = document.createElement('div');
            componentContainer.style.cssText = `
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid ${section.color}30;
            `;

            // Component header with toggle button
            const componentHeader = document.createElement('div');
            componentHeader.style.cssText = `
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 6px;
            `;

            const componentTitle = document.createElement('div');
            componentTitle.style.cssText = `
                font-size: 0.7rem;
                font-weight: 600;
                color: #718096;
            `;
            componentTitle.textContent = `📦 Components (${section.components.length}):`;

            const toggleBtn = document.createElement('button');
            toggleBtn.style.cssText = `
                background: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.3);
                color: #4a5568;
                padding: 2px 8px;
                border-radius: 4px;
                font-size: 0.7rem;
                cursor: pointer;
                transition: all 0.2s;
            `;
            toggleBtn.textContent = 'Show ▼';

            const componentList = document.createElement('div');
            componentList.style.cssText = `
                margin-top: 6px;
                padding-left: 12px;
                border-left: 2px solid ${section.color}40;
                max-height: 0;
                overflow: hidden;
                transition: max-height 0.3s ease;
            `;

            let isExpanded = false;
            toggleBtn.addEventListener('click', () => {
                isExpanded = !isExpanded;
                if (isExpanded) {
                    componentList.style.maxHeight = '1000px';
                    toggleBtn.textContent = 'Hide ▲';
                    toggleBtn.style.background = 'rgba(52, 152, 219, 0.2)';
                } else {
                    componentList.style.maxHeight = '0';
                    toggleBtn.textContent = 'Show ▼';
                    toggleBtn.style.background = 'rgba(255, 255, 255, 0.1)';
                }
            });

            componentHeader.appendChild(componentTitle);
            componentHeader.appendChild(toggleBtn);
            componentContainer.appendChild(componentHeader);

            // Render each component
            section.components.forEach((component, idx) => {
                const componentNode = createComponentNode(component, idx, section.color);
                componentList.appendChild(componentNode);
            });

            componentContainer.appendChild(componentList);
            sectionEl.appendChild(componentContainer);
        }
    }

    return sectionEl;
}

// Helper function to create component node (ADR-011: Three-level hierarchy)
function createComponentNode(component, idx, sectionColor) {
    const node = document.createElement('div');

    // Determine component border color based on type
    const componentColors = {
        'feature': '#2ecc71',
        'testimonial': '#9b59b6',
        'stat': '#f39c12',
        'pricing_tier': '#e74c3c',
        'menu_section': '#3498db',
        'accordion_item': '#1abc9c',
        'tab_item': '#34495e',
        'timeline_event': '#e67e22',
        'team_member': '#16a085',
        'portfolio_item': '#8e44ad'
    };

    const borderColor = componentColors[component.type] || sectionColor;

    node.style.cssText = `
        background: rgba(0, 0, 0, 0.05);
        padding: 8px 12px;
        margin-bottom: 6px;
        border-radius: 4px;
        border-left: 3px solid ${borderColor};
    `;

    // Component name
    const name = document.createElement('div');
    name.style.cssText = `
        font-weight: 600;
        font-size: 0.8rem;
        margin-bottom: 4px;
        color: #2d3748;
    `;
    name.textContent = component.name;
    node.appendChild(name);

    // Component type badge
    const typeBadge = document.createElement('span');
    typeBadge.style.cssText = `
        display: inline-block;
        font-size: 0.65rem;
        padding: 2px 6px;
        background: ${borderColor}20;
        color: ${borderColor};
        border-radius: 3px;
        font-weight: 600;
        margin-bottom: 4px;
    `;
    typeBadge.textContent = component.type;
    node.appendChild(typeBadge);

    // Component fields (WO-032: Full recursive rendering with expand/collapse)
    if (component.fields && Object.keys(component.fields).length > 0) {
        const fieldsContainer = document.createElement('div');
        fieldsContainer.style.cssText = `
            margin-top: 6px;
            padding-top: 6px;
            border-top: 1px solid ${borderColor}30;
        `;

        // Fields header with toggle
        const fieldsHeader = document.createElement('div');
        fieldsHeader.style.cssText = `
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 4px;
            cursor: pointer;
            user-select: none;
        `;

        const fieldsTitle = document.createElement('div');
        fieldsTitle.style.cssText = `
            font-size: 0.7rem;
            font-weight: 600;
            color: #718096;
        `;
        const fieldCount = Object.keys(component.fields).length;
        fieldsTitle.textContent = `📋 Fields (${fieldCount})`;

        const toggleBtn = document.createElement('button');
        toggleBtn.style.cssText = `
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.3);
            color: #4a5568;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.7rem;
            cursor: pointer;
            transition: all 0.2s;
        `;
        toggleBtn.textContent = 'Show ▼';

        fieldsHeader.appendChild(fieldsTitle);
        fieldsHeader.appendChild(toggleBtn);

        // Fields content (collapsed by default)
        const fieldsContent = document.createElement('div');
        fieldsContent.style.cssText = `
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.3s ease;
        `;

        let isExpanded = false;
        let rendered = false;

        const renderFields = () => {
            if (rendered) return;
            rendered = true;

            Object.entries(component.fields).forEach(([key, value]) => {
                const fieldElement = renderFieldValue(key, value, 0, true);
                fieldsContent.appendChild(fieldElement);
            });
        };

        // Toggle handler
        const toggleFields = (e) => {
            e.stopPropagation();
            isExpanded = !isExpanded;

            if (isExpanded) {
                fieldsContent.style.maxHeight = '1000px';
                toggleBtn.textContent = 'Hide ▲';
                toggleBtn.style.background = 'rgba(52, 152, 219, 0.2)';
                renderFields(); // Lazy render on first expand
            } else {
                fieldsContent.style.maxHeight = '0';
                toggleBtn.textContent = 'Show ▼';
                toggleBtn.style.background = 'rgba(255, 255, 255, 0.1)';
            }
        };

        fieldsHeader.addEventListener('click', toggleFields);
        toggleBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            toggleFields(e);
        });

        fieldsContainer.appendChild(fieldsHeader);
        fieldsContainer.appendChild(fieldsContent);
        node.appendChild(fieldsContainer);
    }

    // Metadata badges (tags, salesFunnelId, links)
    const metadata = document.createElement('div');
    metadata.style.cssText = `
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
        margin-top: 6px;
    `;

    // Tags
    if (component.tags && component.tags.length > 0) {
        component.tags.forEach(tag => {
            const tagBadge = document.createElement('span');
            tagBadge.style.cssText = `
                display: inline-block;
                padding: 2px 6px;
                border-radius: 10px;
                font-size: 0.65rem;
                font-weight: 500;
                background: rgba(52, 152, 219, 0.2);
                color: #3498db;
                border: 1px solid #3498db;
            `;
            tagBadge.textContent = tag;
            metadata.appendChild(tagBadge);
        });
    }

    // Sales Funnel ID
    if (component.salesFunnelId) {
        const funnelBadge = document.createElement('span');
        funnelBadge.style.cssText = `
            display: inline-block;
            padding: 2px 6px;
            border-radius: 10px;
            font-size: 0.65rem;
            font-weight: 500;
            background: rgba(241, 196, 15, 0.2);
            color: #f1c40f;
            border: 1px solid #f1c40f;
        `;
        // Combine ID and level if available
        let funnelText = `🎯 ${component.salesFunnelId}`;
        if (component.salesFunnelLevel) {
            funnelText += ` (${component.salesFunnelLevel})`;
        }
        funnelBadge.textContent = funnelText;

        // Add ARIA label for accessibility
        const ariaLabel = component.salesFunnelLevel
            ? `Sales funnel: ${component.salesFunnelId}, Stage: ${component.salesFunnelLevel}`
            : `Sales funnel: ${component.salesFunnelId}`;
        funnelBadge.setAttribute('aria-label', ariaLabel);

        metadata.appendChild(funnelBadge);
    }

    // Links
    if (component.fields && component.fields.url) {
        const linkBadge = document.createElement('span');
        linkBadge.style.cssText = `
            display: inline-block;
            padding: 2px 6px;
            border-radius: 10px;
            font-size: 0.65rem;
            font-weight: 500;
            background: rgba(46, 204, 113, 0.2);
            color: #2ecc71;
            border: 1px solid #2ecc71;
            cursor: pointer;
        `;
        linkBadge.textContent = `🔗 ${component.fields.url}`;
        metadata.appendChild(linkBadge);
    }

    if (metadata.children.length > 0) {
        node.appendChild(metadata);
    }

    return node;
}

// Removed popup/modal code - all data shown inline now

// Set status badge
function setStatus(type, message) {
    statusBadge.className = `status-badge ${type}`;
    statusBadge.textContent = message;
}

// Log progress message (now uses notification panel)
function logProgress(message) {
    // Determine type based on message content
    let type = 'info';
    if (message.includes('✅') || message.toLowerCase().includes('success') || message.toLowerCase().includes('complete')) {
        type = 'success';
    } else if (message.includes('❌') || message.toLowerCase().includes('error') || message.toLowerCase().includes('failed')) {
        type = 'error';
    } else if (message.includes('⚠️') || message.toLowerCase().includes('warning')) {
        type = 'warning';
    }

    addNotification(message, type);
}

// Legacy functions (no-ops, kept for compatibility)
function showProgressLog() {
    // No longer needed - notification panel is always available
}

function hideProgressLog() {
    // No longer needed
}

// Show empty state
function showEmptyState() {
    graphContent.innerHTML = `
        <div class="empty-state">
            <svg width="100" height="100" viewBox="0 0 100 100" fill="none">
                <circle cx="50" cy="50" r="40" stroke="#e2e8f0" stroke-width="4"/>
                <circle cx="50" cy="30" r="8" fill="#cbd5e0"/>
                <circle cx="30" cy="60" r="6" fill="#cbd5e0"/>
                <circle cx="70" cy="60" r="6" fill="#cbd5e0"/>
                <line x1="50" y1="38" x2="33" y2="54" stroke="#cbd5e0" stroke-width="2"/>
                <line x1="50" y1="38" x2="67" y2="54" stroke="#cbd5e0" stroke-width="2"/>
            </svg>
            <p style="font-size: 1.1rem; margin-top: 10px;">No site generated yet</p>
            <p style="font-size: 0.9rem; margin-top: 5px;">Describe your website above and click Generate</p>
        </div>
    `;
}

// Show error message
function showError(message) {
    console.error('[ERROR]', message);

    // Show error in graph canvas
    graphContent.innerHTML = `
        <div class="empty-state">
            <svg width="100" height="100" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                <circle cx="50" cy="50" r="40" stroke="#ef4444" stroke-width="4"/>
                <line x1="35" y1="35" x2="65" y2="65" stroke="#ef4444" stroke-width="4" stroke-linecap="round"/>
                <line x1="65" y1="35" x2="35" y2="65" stroke="#ef4444" stroke-width="4" stroke-linecap="round"/>
            </svg>
            <p style="font-size: 1.1rem; margin-top: 10px; color: #ef4444; font-weight: 600;">Error</p>
            <p style="font-size: 0.9rem; margin-top: 5px; color: #718096;">${escapeHtml(message)}</p>
            <p style="font-size: 0.8rem; margin-top: 10px; color: #a0aec0;">Check browser console for details</p>
        </div>
    `;

    // Log error to notification panel
    addNotification(`❌ ERROR: ${message}`, 'error');
}

// HTML escape helper
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Check AI status
async function checkAIStatus() {
    try {
        const response = await fetch(`${API_BASE}/ai-status`);
        const data = await response.json();

        if (data.ready) {
            aiStatus.className = 'ai-status-indicator ready';
            aiStatus.textContent = '✓';
            generateSiteBtn.disabled = false;

            // Show toast only on first time ready
            if (!aiStatusReady) {
                aiStatusReady = true;
                showToast('AI system ready', 'success', 3000);
            }
        } else {
            aiStatus.className = 'ai-status-indicator loading';
            aiStatus.innerHTML = '<div class="spinner"></div>';
            generateSiteBtn.disabled = true;
            setTimeout(checkAIStatus, 2000);
        }
    } catch (error) {
        aiStatus.className = 'ai-status-indicator offline';
        aiStatus.textContent = '×';
        generateSiteBtn.disabled = true;

        // Show error toast if was previously ready
        if (aiStatusReady) {
            aiStatusReady = false;
            showToast('AI system offline', 'error', 3000);
        }

        setTimeout(checkAIStatus, 5000);
    }
}

// Switch between generate and load modes
function switchMode(mode) {
    if (mode === 'generate') {
        modeGenerateBtn.classList.add('active');
        modeLoadBtn.classList.remove('active');
        generateModeContent.style.display = 'block';
        loadModeContent.style.display = 'none';
    } else {
        modeGenerateBtn.classList.remove('active');
        modeLoadBtn.classList.add('active');
        generateModeContent.style.display = 'none';
        loadModeContent.style.display = 'block';
    }
}

// Handle folder selection from file picker
async function handleFolderSelection(event) {
    const files = Array.from(event.target.files);

    if (files.length === 0) {
        return;
    }

    console.log('[FOLDER LOADER] Selected files:', files.length);

    // Find the folder name (from the first file's path)
    const folderName = files[0].webkitRelativePath.split('/')[0];
    selectedFolderName.textContent = `✓ Selected: ${folderName}`;

    setStatus('generating', 'Loading folder...');
    showProgressLog();
    logProgress(`📂 Loading folder: ${folderName}`);

    try {
        // Find site_config.yaml
        const siteConfigFile = files.find(f => f.name === 'site_config.yaml');
        if (!siteConfigFile) {
            throw new Error('site_config.yaml not found in selected folder');
        }

        // Find all page YAML files in pages/ directory (EXCLUDING collection items)
        const pageFiles = files.filter(f =>
            f.webkitRelativePath.includes('/pages/') &&
            f.name.endsWith('.yaml') &&
            !f.webkitRelativePath.match(/-colllection\//)  // Exclude files in collection folders
        );

        logProgress(`✅ Found site_config.yaml`);
        logProgress(`✅ Found ${pageFiles.length} page files (excluding collection items)`);

        // Find collection item folders (pages/*-colllection/)
        const collectionPattern = /^[^/]+\/pages\/([^/]+)-colllection\//;
        const collectionItemFolders = new Map(); // Map<collectionName, File[]>

        files.forEach(f => {
            const match = f.webkitRelativePath.match(collectionPattern);
            if (match && f.name.endsWith('.yaml')) {
                const collectionName = match[1];
                if (!collectionItemFolders.has(collectionName)) {
                    collectionItemFolders.set(collectionName, []);
                }
                collectionItemFolders.get(collectionName).push(f);
            }
        });

        logProgress(`✅ Found ${collectionItemFolders.size} collection item folders: ${Array.from(collectionItemFolders.keys()).join(', ')}`);

        // Show toast for collection folders found
        if (collectionItemFolders.size > 0) {
            showToast(`Found ${collectionItemFolders.size} collection folders`, 'info', 3000);
        }

        // Read all files
        loadedFiles = {
            folderName: folderName,
            siteConfig: {
                file: siteConfigFile,
                content: await readFileAsText(siteConfigFile)
            },
            pages: []
        };

        // Read pages (and detect which are collections)
        for (const pageFile of pageFiles) {
            const content = await readFileAsText(pageFile);
            const pageName = pageFile.name.replace('.yaml', '');

            const pageData = {
                file: pageFile,
                fileName: pageFile.name,
                pageName: pageName,
                content: content,
                collectionItems: []
            };

            // Check if this page has collection items
            if (collectionItemFolders.has(pageName)) {
                const itemFiles = collectionItemFolders.get(pageName);
                for (const itemFile of itemFiles) {
                    const itemContent = await readFileAsText(itemFile);
                    pageData.collectionItems.push({
                        file: itemFile,
                        fileName: itemFile.name,
                        itemName: itemFile.name.replace('.yaml', ''),
                        content: itemContent
                    });
                }
                logProgress(`📚 Page "${pageName}" has ${pageData.collectionItems.length} collection items`);
            }

            loadedFiles.pages.push(pageData);
        }

        // Show folder info
        folderInfo.style.display = 'block';
        loadedFolderPath.textContent = folderName;
        const totalCollectionItems = loadedFiles.pages.reduce((sum, p) => sum + p.collectionItems.length, 0);
        loadedFileCount.textContent = `1 config + ${pageFiles.length} pages + ${totalCollectionItems} collection items`;

        // Parse and visualize
        await parseAndVisualizeFolder();

        setStatus('complete', `Loaded: ${1 + pageFiles.length + totalCollectionItems} files`);
        logProgress(`✅ All files loaded into memory`);
        logProgress(`📊 Ready to visualize and modify`);

        // Show success toast
        showToast(`Loaded ${1 + pageFiles.length + totalCollectionItems} files successfully`, 'success', 4000);

        // Enable validation buttons and store folder path
        // Note: We store just the folder name, backend will resolve it from config directory
        currentFolderPath = folderName;
        validateBtn.style.display = 'block';
        validationResultsBtn.style.display = 'block';
        logProgress(`✅ Validation available - click "Validate" button`);
        showToast('Validation available', 'info', 3000);

    } catch (error) {
        console.error('[ERROR] Folder loading failed:', error);
        setStatus('error', 'Load failed');
        logProgress(`❌ Error: ${error.message}`);
        showError(error.message);
        showToast(`Load failed: ${error.message}`, 'error', 5000);
        selectedFolderName.textContent = 'No folder selected';
        folderInfo.style.display = 'none';

        // Hide validation buttons on error
        validateBtn.style.display = 'none';
        validationResultsBtn.style.display = 'none';
        currentFolderPath = null;
    }
}

// Read file as text
function readFileAsText(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = reject;
        reader.readAsText(file);
    });
}

// Parse loaded folder and visualize
async function parseAndVisualizeFolder() {
    logProgress('📤 Parsing YAML files...');

    try {
        // Send to backend for YAML parsing and structure extraction
        const response = await fetch(`${API_BASE}/api/parse-folder`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                site_config_yaml: loadedFiles.siteConfig.content,
                pages: loadedFiles.pages.map(p => ({
                    id: p.pageName,
                    yaml: p.content,
                    collection_items: p.collectionItems.map(item => ({
                        id: item.itemName,
                        yaml: item.content
                    }))
                }))
            }),
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to parse YAML');
        }

        const data = await response.json();
        console.log('[FOLDER PARSER] Parsed project:', data);

        currentProject = data.project;
        currentSite = data.project;

        // Populate file selector
        fileSelect.innerHTML = '';

        // Add "Entire Site" option first (for creating new pages/collections or site-wide queries)
        const entireSiteOption = document.createElement('option');
        entireSiteOption.value = 'entire_site';
        entireSiteOption.textContent = '🌐 Entire Site (Create/Scan All Files)';
        fileSelect.appendChild(entireSiteOption);

        // Add separator
        const separator1 = document.createElement('option');
        separator1.disabled = true;
        separator1.textContent = '─────────────────────────';
        fileSelect.appendChild(separator1);

        // Add site config
        const configOption = document.createElement('option');
        configOption.value = 'site_config';
        configOption.textContent = '📋 Site Config (site_config.yaml)';
        fileSelect.appendChild(configOption);

        // Add pages (including collection pages with their items)
        loadedFiles.pages.forEach((page, index) => {
            const option = document.createElement('option');
            option.value = `page_${index}`;
            const isCollection = page.collectionItems.length > 0;
            option.textContent = `${isCollection ? '📚' : '📄'} ${page.pageName} (${page.fileName})${isCollection ? ` - ${page.collectionItems.length} items` : ''}`;
            fileSelect.appendChild(option);
        });

        // Visualize with L2/L3 hierarchy
        visualizeSiteWithHierarchy(data.project);

        logProgress(`✅ Parsed and visualized ${data.project.components.length} components`);
        showToast(`Visualized ${data.project.components.length} components`, 'success', 3000);

    } catch (error) {
        console.error('[ERROR] Parse failed:', error);
        throw error;
    }
}

// Modify config in memory (no disk writes)
async function modifyConfigInMemory() {
    const fileKey = fileSelect.value;
    const prompt = modifyPrompt.value.trim();

    if (!fileKey) {
        showError('Please select a file to modify');
        return;
    }

    if (!prompt) {
        showError('Please describe what you want to change');
        return;
    }

    if (!loadedFiles) {
        showError('No folder loaded');
        return;
    }

    if (isGenerating) {
        return;
    }

    console.log('[IN-MEMORY MODIFIER] Modifying:', {fileKey, prompt});

    isGenerating = true;
    modifyConfigBtn.disabled = true;
    modifyConfigBtn.textContent = '🤖 AI Processing...';
    setStatus('generating', 'Processing request...');
    showProgressLog();

    try {
        // Reset modified files tracker for this operation
        modifiedFiles = [];

        // Check if entire site operation
        if (fileKey === 'entire_site') {
            logProgress(`🌐 Operating on entire site (all files loaded)`);
            logProgress(`📤 Sending all config files to AI...`);

            // Send all files to AI
            const response = await fetch(`${API_BASE}/api/modify-entire-site`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    site_config_yaml: loadedFiles.siteConfig.content,
                    pages: loadedFiles.pages.map(p => ({
                        id: p.pageName,
                        yaml: p.content,
                        collection_items: p.collectionItems.map(item => ({
                            id: item.itemName,
                            yaml: item.content
                        }))
                    })),
                    prompt: prompt
                }),
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Failed to process entire site operation');
            }

            const data = await response.json();
            console.log('[ENTIRE SITE MODIFIER] Response:', data);

            // Update all modified files in memory
            if (data.modified_files) {
                for (const modifiedFile of data.modified_files) {
                    if (modifiedFile.file_type === 'site_config') {
                        loadedFiles.siteConfig.content = modifiedFile.yaml;
                        logProgress(`✅ Updated: site_config.yaml`);
                        // Track modified file
                        modifiedFiles.push({
                            filePath: 'site_config.yaml',
                            content: modifiedFile.yaml,
                            configType: 'site'
                        });
                    } else if (modifiedFile.file_type === 'page' || modifiedFile.file_type === 'collection_page') {
                        const pageIndex = loadedFiles.pages.findIndex(p => p.pageName === modifiedFile.file_id);
                        if (pageIndex >= 0) {
                            loadedFiles.pages[pageIndex].content = modifiedFile.yaml;
                            logProgress(`✅ Updated: ${modifiedFile.file_id}.yaml`);
                            // Track modified file
                            modifiedFiles.push({
                                filePath: `pages/${modifiedFile.file_id}.yaml`,
                                content: modifiedFile.yaml,
                                configType: 'page'
                            });
                        }
                    } else if (modifiedFile.file_type === 'collection_item') {
                        const pageIndex = loadedFiles.pages.findIndex(p => p.pageName === modifiedFile.collection_name);
                        if (pageIndex >= 0) {
                            const itemIndex = loadedFiles.pages[pageIndex].collectionItems.findIndex(i => i.itemName === modifiedFile.file_id);
                            if (itemIndex >= 0) {
                                loadedFiles.pages[pageIndex].collectionItems[itemIndex].content = modifiedFile.yaml;
                                logProgress(`✅ Updated: ${modifiedFile.collection_name}-colllection/${modifiedFile.file_id}.yaml`);
                                // Track modified file
                                modifiedFiles.push({
                                    filePath: `pages/${modifiedFile.collection_name}-colllection/${modifiedFile.file_id}.yaml`,
                                    content: modifiedFile.yaml,
                                    configType: 'collection_item'
                                });
                            }
                        }
                    }
                }
            }

            // Handle new files created
            if (data.new_files) {
                for (const newFile of data.new_files) {
                    if (newFile.file_type === 'page' || newFile.file_type === 'collection_page') {
                        loadedFiles.pages.push({
                            fileName: `${newFile.file_id}.yaml`,
                            pageName: newFile.file_id,
                            content: newFile.yaml,
                            collectionItems: []
                        });
                        logProgress(`✅ Created: ${newFile.file_id}.yaml`);
                        // Track new file as modified
                        modifiedFiles.push({
                            filePath: `pages/${newFile.file_id}.yaml`,
                            content: newFile.yaml,
                            configType: 'page'
                        });
                    } else if (newFile.file_type === 'collection_item') {
                        const pageIndex = loadedFiles.pages.findIndex(p => p.pageName === newFile.collection_name);
                        if (pageIndex >= 0) {
                            loadedFiles.pages[pageIndex].collectionItems.push({
                                fileName: `${newFile.file_id}.yaml`,
                                itemName: newFile.file_id,
                                content: newFile.yaml
                            });
                            logProgress(`✅ Created: ${newFile.collection_name}-colllection/${newFile.file_id}.yaml`);
                            // Track new file as modified
                            modifiedFiles.push({
                                filePath: `pages/${newFile.collection_name}-colllection/${newFile.file_id}.yaml`,
                                content: newFile.yaml,
                                configType: 'collection_item'
                            });
                        }
                    }
                }
            }

            if (data.message) {
                logProgress(`💬 AI: ${data.message}`);
            }

            // Enable save button if any files were modified or created
            if (modifiedFiles.length > 0) {
                console.log(`[SAVE STATE] Tracked ${modifiedFiles.length} modified files:`, modifiedFiles.map(f => f.filePath));
                // Mark first modified file to enable save button
                const firstModified = modifiedFiles[0];
                markConfigAsModified(firstModified.content, firstModified.filePath, firstModified.configType);
                logProgress(`💾 Save button enabled - ${modifiedFiles.length} file(s) modified`);
                showToast(`${modifiedFiles.length} file(s) ready to save`, 'info', 3000);
            }

        } else {
            // Single file modification (existing behavior)
            let currentYaml;
            let fileType;
            let fileId;
            let collectionName;

            if (fileKey === 'site_config') {
                currentYaml = loadedFiles.siteConfig.content;
                fileType = 'site_config';
                fileId = 'site_config';
                logProgress(`📝 Modifying: site_config.yaml`);
            } else if (fileKey.startsWith('page_')) {
                const pageIndex = parseInt(fileKey.split('_')[1]);
                currentYaml = loadedFiles.pages[pageIndex].content;

                // Check if this page has collection items (means it's a collection page)
                if (loadedFiles.pages[pageIndex].collectionItems.length > 0) {
                    fileType = 'collection_page';
                } else {
                    fileType = 'page';
                }

                fileId = loadedFiles.pages[pageIndex].pageName;
                logProgress(`📝 Modifying: ${loadedFiles.pages[pageIndex].fileName}`);
            } else if (fileKey.startsWith('collection_item_')) {
                const parts = fileKey.split('_');
                const pageIndex = parseInt(parts[2]);
                const itemIndex = parseInt(parts[3]);
                currentYaml = loadedFiles.pages[pageIndex].collectionItems[itemIndex].content;
                fileType = 'collection_item';
                collectionName = loadedFiles.pages[pageIndex].pageName;
                fileId = loadedFiles.pages[pageIndex].collectionItems[itemIndex].itemName;
                logProgress(`📝 Modifying: ${collectionName}-colllection/${fileId}.yaml`);
            }

            logProgress(`📤 Sending to AI for modification...`);

            // Send to AI for modification
            const response = await fetch(`${API_BASE}/api/modify-in-memory`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    current_yaml: currentYaml,
                    file_type: fileType,
                    file_id: fileId,
                    collection_name: collectionName,
                    prompt: prompt
                }),
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Failed to modify');
            }

            const data = await response.json();
            console.log('[IN-MEMORY MODIFIER] Modified:', data);

            // Update in-memory content
            if (fileKey === 'site_config') {
                loadedFiles.siteConfig.content = data.modified_yaml;
            } else if (fileKey.startsWith('page_')) {
                const pageIndex = parseInt(fileKey.split('_')[1]);
                loadedFiles.pages[pageIndex].content = data.modified_yaml;
            } else if (fileKey.startsWith('collection_item_')) {
                const parts = fileKey.split('_');
                const pageIndex = parseInt(parts[2]);
                const itemIndex = parseInt(parts[3]);
                loadedFiles.pages[pageIndex].collectionItems[itemIndex].content = data.modified_yaml;
            }

            logProgress('✅ Modified in-memory (not saved to disk)');

            // Mark as modified for Phase B save functionality
            let filePath, configType;
            if (fileKey === 'site_config') {
                filePath = 'site_config.yaml';
                configType = 'site';
            } else if (fileKey.startsWith('page_')) {
                const pageIndex = parseInt(fileKey.split('_')[1]);
                filePath = `pages/${loadedFiles.pages[pageIndex].pageName}.yaml`;
                configType = 'page';
            } else if (fileKey.startsWith('collection_item_')) {
                const parts = fileKey.split('_');
                const pageIndex = parseInt(parts[2]);
                const itemIndex = parseInt(parts[3]);
                const collName = loadedFiles.pages[pageIndex].pageName;
                const itemName = loadedFiles.pages[pageIndex].collectionItems[itemIndex].itemName;
                filePath = `pages/${collName}-colllection/${itemName}.yaml`;
                configType = 'collection_item';
            }

            if (filePath && configType) {
                markConfigAsModified(data.modified_yaml, filePath, configType);
                logProgress('💾 Save button enabled - changes ready to save');
            }
        }

        logProgress('🔄 Re-parsing and visualizing...');

        // Re-parse and visualize
        await parseAndVisualizeFolder();

        setStatus('complete', 'Modified (in-memory)');
        modifyPrompt.value = ''; // Clear prompt

        // Show success toast
        showToast('Changes applied successfully (in-memory)', 'success', 4000);

    } catch (error) {
        console.error('[ERROR] Modification failed:', error);
        setStatus('error', 'Modification failed');
        logProgress(`❌ Error: ${error.message}`);
        showError(error.message);
        showToast(`Modification failed: ${error.message}`, 'error', 5000);
    } finally {
        isGenerating = false;
        modifyConfigBtn.disabled = false;
        modifyConfigBtn.textContent = '🤖 Execute Prompt';
    }
}

// ============================================================================
// Validation Functions
// ============================================================================

async function validateConfig() {
    if (!currentFolderPath) {
        showError('No folder loaded. Please load a config folder first.');
        return;
    }

    console.log('[VALIDATION] Starting validation for:', currentFolderPath);

    validateBtn.disabled = true;
    validateBtn.textContent = '⏳ Validating...';
    setStatus('generating', 'Running validation...');
    logProgress('🔍 Running config validation...');

    try {
        const response = await fetch(`${API_BASE}/api/validate-config`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                folder_path: currentFolderPath
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Validation request failed');
        }

        const data = await response.json();
        console.log('[VALIDATION] Results:', data);

        // Store results
        validationResults = data;

        // Enable results button
        validationResultsBtn.disabled = false;

        // Update status
        if (data.success) {
            setStatus('complete', 'Validation passed ✓');
            logProgress(`✅ Validation passed! (${data.summary.passed} checks)`);
            showToast(`Validation passed (${data.summary.passed} checks)`, 'success', 4000);
        } else {
            setStatus('error', 'Validation failed ✗');
            logProgress(`❌ Validation failed (${data.summary.failed} errors, ${data.summary.warnings} warnings)`);
            showToast(`Validation failed: ${data.summary.failed} errors, ${data.summary.warnings} warnings`, 'error', 5000);
        }

        // Auto-show results
        showValidationModal();

    } catch (error) {
        console.error('[VALIDATION] Error:', error);
        setStatus('error', 'Validation error');
        logProgress(`❌ Validation error: ${error.message}`);
        showError(`Validation failed: ${error.message}`);
        showToast(`Validation error: ${error.message}`, 'error', 5000);
    } finally {
        validateBtn.disabled = false;
        validateBtn.textContent = '✓ Validate';
    }
}

function showValidationModal() {
    if (!validationResults) {
        return;
    }

    const summary = validationResults.summary;

    // Build summary HTML
    const summaryClass = validationResults.success ? 'success' : 'error';
    const summaryIcon = validationResults.success ? '✓' : '✗';

    validationSummary.className = `validation-summary ${summaryClass}`;
    validationSummary.innerHTML = `
        <div style="font-weight: 600; font-size: 1.1rem; margin-bottom: 8px;">
            ${summaryIcon} Validation ${validationResults.success ? 'Passed' : 'Failed'}
        </div>
        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 12px;">
            <div>
                <div style="font-size: 0.8rem; color: #718096; text-transform: uppercase;">Total Checks</div>
                <div style="font-size: 1.3rem; font-weight: 700;">${summary.total_checks}</div>
            </div>
            <div>
                <div style="font-size: 0.8rem; color: #718096; text-transform: uppercase;">Passed</div>
                <div style="font-size: 1.3rem; font-weight: 700; color: #10b981;">✓ ${summary.passed}</div>
            </div>
            <div>
                <div style="font-size: 0.8rem; color: #718096; text-transform: uppercase;">Failed</div>
                <div style="font-size: 1.3rem; font-weight: 700; color: #ef4444;">✗ ${summary.failed}</div>
            </div>
            <div>
                <div style="font-size: 0.8rem; color: #718096; text-transform: uppercase;">Warnings</div>
                <div style="font-size: 1.3rem; font-weight: 700; color: #f59e0b;">⚠ ${summary.warnings}</div>
            </div>
        </div>
    `;

    // Set log content
    validationLog.textContent = validationResults.log;

    // Show modal
    validationModal.style.display = 'flex';
}

function closeValidationModal() {
    validationModal.style.display = 'none';
}

async function copyValidationResults() {
    if (!validationResults) {
        return;
    }

    try {
        const textToCopy = validationResults.log;
        await navigator.clipboard.writeText(textToCopy);

        // Visual feedback
        const originalText = copyValidationBtn.textContent;
        copyValidationBtn.textContent = '✓ Copied!';
        copyValidationBtn.style.background = '#10b981';

        setTimeout(() => {
            copyValidationBtn.textContent = originalText;
            copyValidationBtn.style.background = '#667eea';
        }, 2000);

        console.log('[VALIDATION] Results copied to clipboard');
    } catch (error) {
        console.error('[VALIDATION] Copy failed:', error);
        showError('Failed to copy to clipboard');
    }
}

// =============================================================================
// SAVE FUNCTIONALITY (Phase B)
// =============================================================================

// State for tracking unsaved changes
let hasUnsavedChanges = false;
let currentConfigContent = null;
let currentConfigType = null;
let currentFilePath = null;
let modifiedFiles = []; // Track all modified files for bulk save

/**
 * Save modified config to disk with validation and backup.
 */
async function saveConfig(projectId, filePath, content, configType, validateOnly = false) {
    try {
        console.log(`[SAVE] Saving config: ${filePath} (validate_only=${validateOnly})`);

        const response = await fetch(`${API_BASE}/api/save-config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                project_id: projectId,
                file_path: filePath,
                content: content,
                config_type: configType,
                validate_only: validateOnly
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Save failed');
        }

        return data;
    } catch (error) {
        console.error('[SAVE] Error:', error);
        throw error;
    }
}

/**
 * Validate config without saving (dry-run mode).
 */
async function validateConfigBeforeSave(projectId, filePath, content, configType) {
    return saveConfig(projectId, filePath, content, configType, true);
}

/**
 * Show validation errors in modal.
 */
function showValidationErrorsModal(errors) {
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0, 0, 0, 0.8);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
    `;

    const modalContent = document.createElement('div');
    modalContent.style.cssText = `
        background: #1a1a2e;
        border-radius: 8px;
        padding: 24px;
        max-width: 600px;
        max-height: 70vh;
        overflow-y: auto;
        border: 1px solid #e74c3c;
    `;

    const title = document.createElement('h3');
    title.textContent = '❌ Validation Failed';
    title.style.cssText = 'color: #e74c3c; margin-bottom: 16px;';

    const errorList = document.createElement('ul');
    errorList.style.cssText = `
        list-style: none;
        padding: 0;
        margin: 0;
        color: #fff;
    `;

    errors.forEach(error => {
        const li = document.createElement('li');
        li.textContent = `• ${error}`;
        li.style.cssText = 'padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.1);';
        errorList.appendChild(li);
    });

    const closeBtn = document.createElement('button');
    closeBtn.textContent = 'Close';
    closeBtn.style.cssText = `
        margin-top: 16px;
        padding: 8px 16px;
        background: #667eea;
        color: white;
        border: none;
        border-radius: 4px;
        cursor: pointer;
    `;
    closeBtn.onclick = () => modal.remove();

    modalContent.appendChild(title);
    modalContent.appendChild(errorList);
    modalContent.appendChild(closeBtn);
    modal.appendChild(modalContent);
    document.body.appendChild(modal);

    // Close on overlay click
    modal.onclick = (e) => {
        if (e.target === modal) modal.remove();
    };
}

/**
 * Add notification to the notification panel (progress-log style).
 */
function addNotification(message, type = 'info') {
    const panel = document.getElementById('notification-panel-content');
    if (!panel) return;

    // Remove "no notifications" message if present
    const emptyMsg = panel.querySelector('[style*="text-align: center"]');
    if (emptyMsg) {
        emptyMsg.remove();
    }

    const now = new Date();
    const timestamp = `[${now.toLocaleTimeString()}]`;

    const notification = document.createElement('div');
    notification.className = 'log-entry';

    // Apply zebra striping by counting existing entries
    const existingEntries = panel.querySelectorAll('.log-entry');
    const isEven = existingEntries.length % 2 === 0;
    const bgColor = isEven ? '#ffffff' : '#f7fafc';

    notification.style.cssText = `
        padding: 8px 12px;
        border-bottom: 1px solid #e2e8f0;
        background: ${bgColor};
    `;

    const timeSpan = document.createElement('span');
    timeSpan.className = 'log-time';
    timeSpan.style.cssText = `
        color: #a0aec0;
        margin-right: 10px;
    `;
    timeSpan.textContent = timestamp;

    const messageSpan = document.createElement('span');
    messageSpan.className = 'log-message';
    messageSpan.style.cssText = `
        color: #2d3748;
    `;
    messageSpan.textContent = message;

    notification.appendChild(timeSpan);
    notification.appendChild(messageSpan);

    panel.insertBefore(notification, panel.firstChild);

    // Re-apply zebra striping to all entries after insertion
    updateZebraStriping();

    // Update badge count
    updateNotificationBadge();

    // Auto-scroll to top
    panel.scrollTop = 0;
}

/**
 * Update zebra striping for all notification entries.
 */
function updateZebraStriping() {
    const panel = document.getElementById('notification-panel-content');
    if (!panel) return;

    const entries = panel.querySelectorAll('.log-entry');
    entries.forEach((entry, index) => {
        const bgColor = index % 2 === 0 ? '#ffffff' : '#f7fafc';
        entry.style.background = bgColor;
    });
}

/**
 * Update notification badge count.
 */
function updateNotificationBadge() {
    const panel = document.getElementById('notification-panel-content');
    const badge = document.getElementById('notification-badge');
    if (!panel || !badge) return;

    const count = panel.children.length;
    badge.textContent = count > 99 ? '99+' : count;
    badge.style.display = count > 0 ? 'flex' : 'none';
}

/**
 * Toggle notification panel.
 */
function toggleNotificationPanel() {
    const panel = document.getElementById('notification-panel');
    const button = document.getElementById('notification-toggle-btn');
    const badge = document.getElementById('notification-badge');

    if (!panel || !button) return;

    const isOpen = panel.classList.contains('open');

    if (isOpen) {
        // Close panel
        panel.classList.remove('open');

        // Restore bell icon and badge
        button.innerHTML = '🔔';
        const newBadge = document.createElement('span');
        newBadge.id = 'notification-badge';
        newBadge.className = 'notification-badge';
        newBadge.style.display = badge ? badge.style.display : 'none';
        newBadge.textContent = badge ? badge.textContent : '0';
        button.appendChild(newBadge);
    } else {
        // Open panel
        panel.classList.add('open');

        // Show close icon and badge
        button.innerHTML = '✕';
        const newBadge = document.createElement('span');
        newBadge.id = 'notification-badge';
        newBadge.className = 'notification-badge';
        newBadge.style.display = badge ? badge.style.display : 'none';
        newBadge.textContent = badge ? badge.textContent : '0';
        button.appendChild(newBadge);
    }
}

/**
 * Clear all notifications.
 */
function clearAllNotifications() {
    const panel = document.getElementById('notification-panel-content');
    if (!panel) return;

    panel.innerHTML = '<div style="text-align: center; color: #a0aec0; padding: 20px; font-family: Monaco, Courier New, monospace;">No notifications</div>';
    updateNotificationBadge();
}

/**
 * Close notification panel.
 */
function closeNotificationPanel() {
    toggleNotificationPanel();
}

/**
 * Show success notification (alias for compatibility).
 */
function showSuccessToast(message, backupPath = null) {
    let fullMessage = message;
    if (backupPath) {
        fullMessage += ` (Backup: ${backupPath})`;
    }
    addNotification(fullMessage, 'success');
}

/**
 * Show toast (alias for compatibility).
 */
function showToast(message, type = 'info', duration = null) {
    addNotification(message, type);
}

/**
 * Handle save button click.
 */
async function handleSaveConfig() {
    console.log('=================================================');
    console.log('[SAVE] ⚡ SAVE BUTTON CLICKED!');
    console.log('[SAVE] currentFolderPath:', currentFolderPath);
    console.log('[SAVE] hasUnsavedChanges:', hasUnsavedChanges);
    console.log('[SAVE] modifiedFiles.length:', modifiedFiles.length);
    console.log('[SAVE] currentConfigContent exists:', !!currentConfigContent);
    console.log('=================================================');

    if (!currentFolderPath) {
        console.error('[SAVE] ❌ NO FOLDER PATH - Cannot save!');
        showError('No project loaded - please load a folder first');
        alert('ERROR: No project loaded - please load a folder first');
        return;
    }

    if (modifiedFiles.length === 0 && !currentConfigContent) {
        console.error('[SAVE] ❌ NO FILES TO SAVE!');
        showError('No config loaded to save');
        alert('ERROR: No config loaded to save');
        return;
    }

    const saveBtn = document.getElementById('save-config-btn');
    if (!saveBtn) {
        console.error('[SAVE] ❌ SAVE BUTTON NOT FOUND IN DOM!');
        alert('CRITICAL ERROR: Save button not found!');
        return;
    }

    console.log('[SAVE] ✅ Save button found, proceeding...');
    const originalText = saveBtn.textContent;

    try {
        console.log('[SAVE] 🔄 Starting save process...');
        // Disable button and show loading
        saveBtn.disabled = true;
        saveBtn.textContent = '💾 Saving...';
        console.log('[SAVE] Button disabled, showing "Saving..." state');

        const filesToSave = modifiedFiles.length > 0 ? modifiedFiles : [{
            filePath: currentFilePath,
            content: currentConfigContent,
            configType: currentConfigType
        }];

        console.log(`[SAVE] Starting save for ${filesToSave.length} file(s) in project: ${currentFolderPath}`);
        logProgress(`💾 Saving ${filesToSave.length} file(s) to ${currentFolderPath}...`);

        let savedCount = 0;
        let failedCount = 0;
        const errors = [];

        // Save each file
        for (const file of filesToSave) {
            try {
                // Validate first
                console.log(`[SAVE] Validating ${file.filePath}...`);
                const validationResult = await validateConfigBeforeSave(
                    currentFolderPath,
                    file.filePath,
                    file.content,
                    file.configType
                );

                if (!validationResult.validation_passed) {
                    errors.push(`${file.filePath}: ${validationResult.validation_errors.join(', ')}`);
                    failedCount++;
                    continue;
                }

                // Save to disk
                console.log(`[SAVE] Saving ${file.filePath}...`);
                const saveResult = await saveConfig(
                    currentFolderPath,
                    file.filePath,
                    file.content,
                    file.configType,
                    false
                );

                console.log(`[SAVE] Save result for ${file.filePath}:`, saveResult);

                if (saveResult.success) {
                    console.log(`[SAVE] ✅ SUCCESS - File saved: ${file.filePath}`);
                    logProgress(`✅ Saved: ${file.filePath}`);
                    savedCount++;
                } else {
                    console.log(`[SAVE] ❌ FAILED - File not saved: ${file.filePath}`);
                    errors.push(`${file.filePath}: ${saveResult.message}`);
                    failedCount++;
                }

            } catch (error) {
                console.error(`[SAVE] Failed to save ${file.filePath}:`, error);
                errors.push(`${file.filePath}: ${error.message}`);
                failedCount++;
            }
        }

        // Show results
        console.log(`[SAVE] 📊 Save complete - savedCount: ${savedCount}, failedCount: ${failedCount}`);

        if (savedCount > 0) {
            console.log(`[SAVE] 🎉 Showing success toast for ${savedCount} file(s)`);
            showSuccessToast(`Saved ${savedCount} file(s) successfully to ${currentFolderPath}`);
            logProgress(`🎉 Successfully saved ${savedCount} file(s) to ${currentFolderPath}`);
        }

        if (failedCount > 0) {
            console.log(`[SAVE] 💥 Showing errors for ${failedCount} failed file(s)`);
            showValidationErrorsModal(errors);
            showError(`Failed to save ${failedCount} file(s)`);
        } else {
            // All saved successfully
            console.log(`[SAVE] ✨ All files saved successfully - clearing state`);
            hasUnsavedChanges = false;
            modifiedFiles = [];
            currentConfigContent = null;
            currentFilePath = null;
            currentConfigType = null;
            updateSaveButtonState();
        }

    } catch (error) {
        console.error('[SAVE] ❌❌❌ SAVE FAILED WITH EXCEPTION ❌❌❌');
        console.error('[SAVE] Error:', error);
        console.error('[SAVE] Stack:', error.stack);
        showError(`Save failed: ${error.message}`);
        alert(`SAVE FAILED: ${error.message}`);
        logProgress(`❌ Save failed: ${error.message}`);
    } finally {
        console.log('[SAVE] 🔄 Finally block: Re-enabling button');
        saveBtn.disabled = false;
        saveBtn.textContent = originalText;
        console.log('[SAVE] ✅ Button re-enabled');
    }
}

// Make sure the function is globally accessible for onclick handler
window.handleSaveConfig = handleSaveConfig;

/**
 * Update save button state based on unsaved changes.
 */
function updateSaveButtonState() {
    const saveBtn = document.getElementById('save-config-btn');
    const indicator = document.getElementById('save-indicator');

    if (!saveBtn || !indicator) {
        console.log('[SAVE STATE] Save button or indicator not found in DOM');
        return;
    }

    if (hasUnsavedChanges) {
        console.log(`[SAVE STATE] 🟢 ENABLING SAVE BUTTON (${modifiedFiles.length} modified files)`);
        saveBtn.disabled = false;
        saveBtn.removeAttribute('disabled'); // Explicitly remove disabled attribute
        saveBtn.style.opacity = '1';
        saveBtn.style.cursor = 'pointer';
        indicator.className = 'validation-indicator modified';
        indicator.textContent = '●';

        // Show count of modified files if multiple
        const count = modifiedFiles.length;
        if (count > 1) {
            indicator.title = `${count} files with unsaved changes`;
            saveBtn.textContent = `💾 Save All (${count})`;
        } else if (count === 1) {
            indicator.title = 'Unsaved changes';
            saveBtn.textContent = '💾 Save';
        } else {
            indicator.title = 'Unsaved changes';
            saveBtn.textContent = '💾 Save';
        }
        console.log(`[SAVE STATE] ✅ Save button ENABLED - ready to save ${count} file(s)`);
    } else {
        console.log('[SAVE STATE] 🔴 DISABLING SAVE BUTTON (no unsaved changes)');
        saveBtn.disabled = true;
        saveBtn.setAttribute('disabled', 'true');
        saveBtn.style.opacity = '0.5';
        saveBtn.style.cursor = 'not-allowed';
        indicator.className = 'validation-indicator saved';
        indicator.textContent = '✓';
        indicator.title = 'All changes saved';
        saveBtn.textContent = '💾 Save';
    }
}

// Log state on page load
console.log('[SAVE STATE] Module loaded - initial state:', {
    hasUnsavedChanges,
    modifiedFilesLength: modifiedFiles.length,
    currentFolderPath
});

/**
 * Mark config as modified (unsaved changes).
 */
function markConfigAsModified(content, filePath, configType) {
    console.log(`[SAVE STATE] Marking file as modified: ${filePath} (type: ${configType})`);

    currentConfigContent = content;
    currentFilePath = filePath;
    currentConfigType = configType;
    hasUnsavedChanges = true;

    // Add to modifiedFiles if not already present
    const existingIndex = modifiedFiles.findIndex(f => f.filePath === filePath);
    if (existingIndex >= 0) {
        // Update existing entry
        modifiedFiles[existingIndex] = { filePath, content, configType };
        console.log(`[SAVE STATE] Updated existing file in modifiedFiles array`);
    } else {
        // Add new entry
        modifiedFiles.push({ filePath, content, configType });
        console.log(`[SAVE STATE] Added new file to modifiedFiles array`);
    }

    console.log(`[SAVE STATE] Total modified files: ${modifiedFiles.length}, hasUnsavedChanges: ${hasUnsavedChanges}`);
    updateSaveButtonState();
    console.log(`[SAVE STATE] Save button state updated`);
}

/**
 * Warn before closing with unsaved changes.
 */
window.addEventListener('beforeunload', (e) => {
    if (hasUnsavedChanges) {
        e.preventDefault();
        e.returnValue = 'You have unsaved changes. Are you sure you want to leave?';
        return e.returnValue;
    }
});

// ============================================================================
// GRAPH CANVAS ZOOM AND PAN FUNCTIONS
// ============================================================================

/**
 * Zoom the graph canvas
 */
function zoomGraphCanvas(delta, centerX = null, centerY = null) {
    const oldZoom = graphZoom;
    graphZoom = Math.max(GRAPH_MIN_ZOOM, Math.min(GRAPH_MAX_ZOOM, graphZoom + delta));

    // If zoom at bounds, don't do anything
    if (graphZoom === oldZoom) return;

    // If center point provided (e.g., mouse position), zoom toward that point
    if (centerX !== null && centerY !== null) {
        const rect = graphViewport.getBoundingClientRect();
        const relX = centerX - rect.left;
        const relY = centerY - rect.top;

        // Adjust pan to keep the point under cursor stationary
        graphPanX = relX - (relX - graphPanX) * (graphZoom / oldZoom);
        graphPanY = relY - (relY - graphPanY) * (graphZoom / oldZoom);
    }

    updateGraphTransform();
}

/**
 * Handle mouse wheel for zooming
 */
function handleGraphWheel(e) {
    // Only zoom with Ctrl/Cmd key
    if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
        const delta = e.deltaY > 0 ? -GRAPH_ZOOM_STEP : GRAPH_ZOOM_STEP;
        zoomGraphCanvas(delta, e.clientX, e.clientY);
    }
}

/**
 * Handle mouse down for panning
 */
function handleGraphMouseDown(e) {
    // Only pan with left mouse button
    if (e.button !== 0) return;

    graphIsDragging = true;
    graphDragStartX = e.clientX - graphPanX;
    graphDragStartY = e.clientY - graphPanY;
    graphCanvas.classList.add('grabbing');
    e.preventDefault();
}

/**
 * Handle mouse move for panning
 */
function handleGraphMouseMove(e) {
    if (!graphIsDragging) return;

    graphPanX = e.clientX - graphDragStartX;
    graphPanY = e.clientY - graphDragStartY;
    updateGraphTransform();
}

/**
 * Handle mouse up to stop panning
 */
function handleGraphMouseUp() {
    graphIsDragging = false;
    graphCanvas.classList.remove('grabbing');
}

/**
 * Reset graph canvas view to default
 */
function resetGraphView() {
    graphZoom = 1;
    graphPanX = 0;
    graphPanY = 0;
    updateGraphTransform();
}

/**
 * Update graph canvas transform
 */
function updateGraphTransform() {
    graphContent.style.transform = `translate(${graphPanX}px, ${graphPanY}px) scale(${graphZoom})`;
    graphZoomIndicator.textContent = `${Math.round(graphZoom * 100)}%`;
}

// Initial state
showEmptyState();
setStatus('idle', 'Idle');

// Auto-load project if URL parameters are present (coming from isometric view)
if (isLanguageFiltered && filterProjectId) {
    console.log(`[GRAPH-V2] Auto-loading project: ${filterProjectId}, language: ${filterLang}`);

    // Load the project from API
    fetch(`${API_BASE}/api/projects/${filterProjectId}`)
        .then(response => response.json())
        .then(data => {
            currentSite = data;
            currentProject = filterProjectId;

            // Filter components by language
            const site = data.project || data.site || data;
            const allComponents = site.components || [];

            // Filter to only components that support this language
            const filteredComponents = allComponents.filter(component => {
                // Config is always shown
                if (component.type === 'config' || component.page_category === 'config') {
                    return true;
                }

                // Check if component has this language
                const componentLanguages = component.languages || [];
                return componentLanguages.some(lang => {
                    const langCode = typeof lang === 'string' ? lang : lang.code;
                    return langCode === filterLang;
                });
            });

            // Create filtered site
            const filteredSite = {
                ...site,
                components: filteredComponents
            };

            console.log(`[GRAPH-V2] Filtered ${allComponents.length} → ${filteredComponents.length} components for language ${filterLang}`);

            // Visualize filtered site
            visualizeSiteWithHierarchy(filteredSite);
            setStatus('success', `Showing ${filterLang.toUpperCase()} content (${filteredComponents.length} components)`);
        })
        .catch(error => {
            console.error('[GRAPH-V2] Failed to auto-load:', error);
            setStatus('error', 'Failed to load project');
        });
}
