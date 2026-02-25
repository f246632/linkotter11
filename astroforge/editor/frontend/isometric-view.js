// ASTROFORGE Language Selector - builds on existing graph-v2

const API_BASE = window.location.origin;

// DOM Elements
const projectSelect = document.getElementById('project-select');
const loadBtn = document.getElementById('load-btn');
const mainContent = document.getElementById('main-content');
const loadingState = document.getElementById('loading-state');

// State
let currentProject = null;

// Initialize - load projects
loadProjects();

// Load projects from API (same as graph-v2)
async function loadProjects() {
    try {
        const response = await fetch(`${API_BASE}/api/projects`);
        const data = await response.json();
        const projects = data.projects || [];

        projectSelect.innerHTML = '<option value="">-- Select Project --</option>';
        projects.forEach(project => {
            const option = document.createElement('option');
            option.value = project.id || project.name;
            option.textContent = project.name;
            projectSelect.appendChild(option);
        });
    } catch (error) {
        console.error('Failed to load projects:', error);
        projectSelect.innerHTML = '<option value="">Error loading projects</option>';
    }
}

// Load button click handler
loadBtn.addEventListener('click', async () => {
    const projectId = projectSelect.value;
    if (!projectId) {
        alert('Please select a project');
        return;
    }

    // Show loading
    loadingState.innerHTML = '<div class="spinner"></div><p>Loading project...</p>';

    try {
        const response = await fetch(`${API_BASE}/api/projects/${projectId}`);
        const data = await response.json();
        currentProject = data;
        renderLanguageSelector(data, projectId);
    } catch (error) {
        console.error('Failed to load project:', error);
        loadingState.innerHTML = `<p style="color: #e53e3e;">Failed to load project: ${error.message}</p>`;
    }
});

// Render language selector
function renderLanguageSelector(project, projectId) {
    const site = project.project || project.site || project;
    const components = site.components || [];

    // Find config
    const config = components.find(c => c.type === 'config' || c.page_category === 'config');
    const languages = config?.languages || [];

    if (languages.length === 0) {
        mainContent.innerHTML = '<div class="loading-state"><p>No languages configured in this project</p></div>';
        return;
    }

    // Calculate stats per language
    const languageStats = {};
    languages.forEach(lang => {
        const langCode = typeof lang === 'string' ? lang : lang.code;
        languageStats[langCode] = { pages: 0, sections: 0 };
    });

    components.forEach(component => {
        if (component.type === 'page' || component.page_category === 'regular_page') {
            const componentLanguages = component.languages || [];
            componentLanguages.forEach(lang => {
                const langCode = typeof lang === 'string' ? lang : lang.code;
                if (languageStats[langCode]) {
                    languageStats[langCode].pages++;
                    if (component.structure && component.structure.sections) {
                        languageStats[langCode].sections += component.structure.sections.length;
                    }
                }
            });
        }
    });

    // Render config info
    const projectName = site.site_name || site.project_name || config?.name || 'Project';
    const domain = site.site_domain || 'N/A';

    let html = `
        <div class="config-info">
            <div class="config-title">⚙️ ${projectName}</div>
            <div class="config-meta">
                <div class="meta-label">Domain:</div>
                <div class="meta-value">${domain}</div>
                <div class="meta-label">Languages:</div>
                <div class="meta-value">${languages.length} configured</div>
            </div>
        </div>
        <div class="language-cards">
    `;

    // Render language cards
    languages.forEach(lang => {
        const langCode = typeof lang === 'string' ? lang : lang.code;
        const langName = typeof lang === 'string' ? lang : (lang.name || langCode);
        const stats = languageStats[langCode] || { pages: 0, sections: 0 };

        // Language flag emojis
        const flagEmojis = {
            'hr': '🇭🇷', 'en': '🇬🇧', 'de': '🇩🇪', 'fr': '🇫🇷',
            'es': '🇪🇸', 'it': '🇮🇹', 'pt': '🇵🇹', 'nl': '🇳🇱',
            'pl': '🇵🇱', 'cs': '🇨🇿', 'sk': '🇸🇰', 'hu': '🇭🇺',
            'ro': '🇷🇴', 'bg': '🇧🇬', 'sl': '🇸🇮', 'sr': '🇷🇸'
        };
        const flag = flagEmojis[langCode.toLowerCase()] || '🌐';

        html += `
            <div class="language-card" data-lang="${langCode}" data-project="${projectId}">
                <div class="lang-flag">${flag}</div>
                <div class="lang-name">${langName}</div>
                <div class="lang-code">${langCode}</div>
                <div class="lang-stats">
                    <div class="stat-box">
                        <div class="stat-value">${stats.pages}</div>
                        <div class="stat-label">Pages</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-value">${stats.sections}</div>
                        <div class="stat-label">Sections</div>
                    </div>
                </div>
            </div>
        `;
    });

    html += '</div>';
    mainContent.innerHTML = html;

    // Add click handlers
    document.querySelectorAll('.language-card').forEach(card => {
        card.addEventListener('click', () => {
            const lang = card.dataset.lang;
            const proj = card.dataset.project;
            window.location.href = `/graph-v2?project=${encodeURIComponent(proj)}&lang=${lang}`;
        });
    });
}
