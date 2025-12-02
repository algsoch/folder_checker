// API Base URL (will use same origin in production)
const API_BASE = window.location.origin;

// DOM Elements
const driveInput = document.getElementById('driveInput');
const checkBtn = document.getElementById('checkBtn');
const resultsSection = document.getElementById('resultsSection');
const resultsContent = document.getElementById('resultsContent');
const copyBtn = document.getElementById('copyBtn');

const bulkInput = document.getElementById('bulkInput');
const bulkCheckBtn = document.getElementById('bulkCheckBtn');
const bulkResults = document.getElementById('bulkResults');

const treeInput = document.getElementById('treeInput');
const treeBtn = document.getElementById('treeBtn');
const treeResults = document.getElementById('treeResults');

const toast = document.getElementById('toast');

// Current result for copying
let currentDriveUrl = null;
let currentGithubUrl = null;

// Event Listeners
checkBtn.addEventListener('click', checkSingleId);
driveInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') checkSingleId();
});

copyBtn.addEventListener('click', copyLinkToClipboard);

bulkCheckBtn.addEventListener('click', checkBulkIds);
treeBtn.addEventListener('click', exploreFileTree);

// Helper Functions
function showToast(message, type = 'success') {
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function setLoading(button, isLoading) {
    const btnText = button.querySelector('.btn-text');
    const loader = button.querySelector('.loader');
    
    if (isLoading) {
        btnText.style.display = 'none';
        loader.style.display = 'block';
        button.disabled = true;
    } else {
        btnText.style.display = 'inline';
        loader.style.display = 'none';
        button.disabled = false;
    }
}

function getAccessBadge(access) {
    const badges = {
        'accessible': { class: 'badge-success', text: '✓ Accessible' },
        'github_public': { class: 'badge-success', text: '✓ Public (GitHub)' },
        'not_shared': { class: 'badge-warning', text: '⚠ Not Shared' },
        'not_found': { class: 'badge-error', text: '✗ Not Found' },
        'error': { class: 'badge-error', text: '✗ Error' }
    };
    
    const badge = badges[access] || badges['error'];
    return `<span class="badge ${badge.class}">${badge.text}</span>`;
}

function getTypeIcon(type) {
    return type === 'folder' ? '📁' : '📄';
}

function renderResults(data) {
    currentDriveUrl = data.drive_url || null;
    currentGithubUrl = data.github_url || null;
    
    let html = '';
    
    // Exists
    html += `
        <div class="result-item ${data.exists ? 'success' : 'error'}">
            <span class="result-label">Exists:</span>
            <span class="result-value">${data.exists ? '✓ Yes' : '✗ No'}</span>
        </div>
    `;
    
    // Access Status
    html += `
        <div class="result-item ${data.access === 'accessible' ? 'success' : 'warning'}">
            <span class="result-label">Access Status:</span>
            <span class="result-value">${getAccessBadge(data.access)}</span>
        </div>
    `;
    
    // Source badge
    if (data.source) {
        const sourceIcon = data.source === 'github' ? '🔓' : '☁️';
        const sourceName = data.source === 'github' ? 'GitHub' : 'Google Drive';
        html += `
            <div class="result-item">
                <span class="result-label">Source:</span>
                <span class="result-value">${sourceIcon} ${sourceName}</span>
            </div>
        `;
    }
    
    // Name
    if (data.name) {
        html += `
            <div class="result-item">
                <span class="result-label">Name:</span>
                <span class="result-value">${getTypeIcon(data.type)} ${data.name}</span>
            </div>
        `;
    }
    
    // Type
    if (data.type) {
        html += `
            <div class="result-item">
                <span class="result-label">Type:</span>
                <span class="result-value">${data.type.charAt(0).toUpperCase() + data.type.slice(1)}</span>
            </div>
        `;
    }
    
    // Drive URL
    if (data.drive_url) {
        html += `
            <div class="result-item success">
                <span class="result-label">Drive Link:</span>
                <span class="result-value" style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
                    <a href="${data.drive_url}" target="_blank" rel="noopener noreferrer">
                        Open in Google Drive →
                    </a>
                    <button class="btn-copy-inline" onclick="copySpecificUrl('${data.drive_url}', 'Drive')" title="Copy Drive URL">
                        📋 Copy
                    </button>
                </span>
            </div>
        `;
    }
    
    // GitHub URL
    if (data.github_url) {
        html += `
            <div class="result-item success">
                <span class="result-label">GitHub Link:</span>
                <span class="result-value" style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
                    <a href="${data.github_url}" target="_blank" rel="noopener noreferrer">
                        Open in GitHub →
                    </a>
                    <button class="btn-copy-inline" onclick="copySpecificUrl('${data.github_url}', 'GitHub')" title="Copy GitHub URL">
                        📋 Copy
                    </button>
                </span>
            </div>
        `;
    }
    
    // Parents
    if (data.parents && data.parents.length > 0) {
        html += `
            <div class="result-item">
                <span class="result-label">Parent IDs:</span>
                <span class="result-value">
                    ${data.parents.map(p => `<code>${p}</code>`).join(', ')}
                </span>
            </div>
        `;
    }
    
    // Suggestion (show prominently if present)
    if (data.suggestion) {
        html += `
            <div class="result-item warning" style="background: #fff3cd; border-left: 4px solid #ffc107; padding: 12px;">
                <span class="result-label">💡 Suggestion:</span>
                <span class="result-value"><strong>${data.suggestion}</strong></span>
            </div>
        `;
    }
    
    // Checked locations (where we looked)
    if (data.checked_locations && data.checked_locations.length > 0) {
        html += `
            <div class="result-item" style="background: #f8f9fa; border-left: 4px solid #6c757d; padding: 12px;">
                <span class="result-label">📍 Checked Locations:</span>
                <span class="result-value">
                    ${data.checked_locations.map(loc => {
                        const icon = loc.service === 'GitHub' ? '🔓' : '☁️';
                        return `${icon} ${loc.service}: ${loc.location || loc.path || 'Direct check'}`;
                    }).join('<br>')}
                </span>
            </div>
        `;
    }
    
    // Error
    if (data.error) {
        html += `
            <div class="result-item error">
                <span class="result-label">Error:</span>
                <span class="result-value">${data.error}</span>
            </div>
        `;
    }
    
    resultsContent.innerHTML = html;
    resultsSection.style.display = 'block';
    
    // If it's a folder and found, automatically load file tree
    if (data.exists && data.type === 'folder' && data.source === 'github') {
        loadFileTree(driveInput.value.trim());
    }
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// API Functions
async function checkSingleId() {
    const driveId = driveInput.value.trim();
    const customRepo = document.getElementById('customGithubRepo')?.value.trim();
    const customFolder = document.getElementById('customDriveFolder')?.value.trim();
    
    if (!driveId) {
        showToast('Please enter a file/folder ID', 'error');
        return;
    }
    
    setLoading(checkBtn, true);
    
    try {
        const payload = { id: driveId };
        if (customRepo) payload.github_repo = customRepo;
        if (customFolder) payload.drive_folder = customFolder;
        
        const response = await fetch(`${API_BASE}/api/check-id`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(payload),
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        renderResults(data);
        
        if (data.access === 'accessible' || data.access === 'github_public') {
            showToast('✓ File/folder found!', 'success');
        } else if (data.access === 'not_shared') {
            showToast('⚠ Found but not shared with service account', 'error');
        } else if (data.access === 'not_found') {
            showToast('✗ File/folder not found', 'error');
        } else if (data.access === 'error') {
            showToast('⚠ Error checking file', 'error');
        }
        
    } catch (error) {
        console.error('Error checking Drive ID:', error);
        showToast('Failed to check Drive ID. Please try again.', 'error');
        resultsSection.style.display = 'none';
    } finally {
        setLoading(checkBtn, false);
    }
}

async function checkBulkIds() {
    const input = bulkInput.value.trim();
    
    if (!input) {
        showToast('Please enter at least one Drive ID or URL', 'error');
        return;
    }
    
    const ids = input.split('\n').map(line => line.trim()).filter(line => line);
    
    if (ids.length === 0) {
        showToast('No valid IDs found', 'error');
        return;
    }
    
    setLoading(bulkCheckBtn, true);
    bulkResults.innerHTML = '<p>Checking...</p>';
    
    const customRepo = document.getElementById('customGithubRepo')?.value.trim();
    const customFolder = document.getElementById('customDriveFolder')?.value.trim();
    
    try {
        const payload = { ids };
        if (customRepo) payload.github_repo = customRepo;
        if (customFolder) payload.drive_folder = customFolder;
        
        const response = await fetch(`${API_BASE}/api/check-bulk`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(payload),
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        if (Array.isArray(data)) {
            renderBulkResults(data);
            showToast(`✓ Checked ${data.length} items`, 'success');
        } else if (data.results) {
            renderBulkResults(data.results);
            showToast(`✓ Checked ${data.total} items`, 'success');
        }
        
    } catch (error) {
        console.error('Error checking bulk IDs:', error);
        showToast('Failed to check bulk IDs. Please try again.', 'error');
        bulkResults.innerHTML = '';
    } finally {
        setLoading(bulkCheckBtn, false);
    }
}

function renderBulkResults(results) {
    let html = '<div class="results-header"><h2>Bulk Results</h2></div>';
    
    results.forEach((result, index) => {
        const statusClass = result.access === 'accessible' || result.access === 'github_public' ? 'success' : 
                           result.access === 'not_shared' ? 'warning' : 'error';
        
        html += `
            <div class="bulk-result-item ${statusClass}" style="
                margin: 16px 0;
                padding: 16px;
                background: white;
                border-radius: 10px;
                border-left: 5px solid ${result.exists ? '#28a745' : '#dc3545'};
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                animation: fadeInUp 0.3s ease-out ${index * 0.1}s both;
            ">
                <h4 style="margin: 0 0 12px 0; color: #495057;">📄 Item ${index + 1}</h4>
                <div class="result-item">
                    <span class="result-label">Name:</span>
                    <span class="result-value">${result.name || 'N/A'}</span>
                </div>
                <div class="result-item">
                    <span class="result-label">Type:</span>
                    <span class="result-value">${result.type ? result.type.charAt(0).toUpperCase() + result.type.slice(1) : 'N/A'}</span>
                </div>
                <div class="result-item">
                    <span class="result-label">Access:</span>
                    <span class="result-value">${getAccessBadge(result.access)}</span>
                </div>
                ${result.github_url ? `
                    <div class="result-item success">
                        <span class="result-label">GitHub Link:</span>
                        <span class="result-value">
                            <a href="${result.github_url}" target="_blank" rel="noopener noreferrer" style="
                                color: #667eea;
                                text-decoration: none;
                                font-weight: 600;
                            ">🔗 Open in GitHub →</a>
                        </span>
                    </div>
                ` : ''}
                ${result.drive_url ? `
                    <div class="result-item success">
                        <span class="result-label">Drive Link:</span>
                        <span class="result-value">
                            <a href="${result.drive_url}" target="_blank" rel="noopener noreferrer" style="
                                color: #667eea;
                                text-decoration: none;
                                font-weight: 600;
                            ">🔗 Open in Drive →</a>
                        </span>
                    </div>
                ` : ''}
                ${result.suggestion ? `
                    <div class="result-item" style="background: #fff3cd; padding: 8px; border-radius: 4px; margin-top: 8px;">
                        <span class="result-label">💡 Tip:</span>
                        <span class="result-value">${result.suggestion}</span>
                    </div>
                ` : ''}
            </div>
        `;
    });
    
    bulkResults.innerHTML = html;
}

// Load and display file tree
async function loadFileTree(folderId) {
    try {
        const response = await fetch(`${API_BASE}/api/file-tree`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ id: folderId }),
        });
        
        if (!response.ok) {
            console.log('File tree not available - this is fine, might be a file not a folder');
            return; // Silently return, don't show error
        }
        
        const data = await response.json();
        
        if (data.success && data.tree && data.tree.length > 0) {
            displayFileTree(data);
        } else {
            console.log('No files in folder or empty response');
        }
    } catch (error) {
        console.log('Could not load file tree:', error.message);
        // Don't show error toast - it's optional
    }
}

function displayFileTree(data) {
    if (!data || !data.tree || data.tree.length === 0) return;
    
    let html = `
        <div class="file-tree-section" style="
            margin-top: 24px; 
            padding: 0; 
            background: white; 
            border-radius: 12px; 
            animation: slideInUp 0.5s ease-out;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            overflow: hidden;
        ">
            <div style="padding: 16px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
                <h3 style="margin: 0; font-size: 1.3em;">📁 Files Inside This Folder</h3>
                <p style="margin: 6px 0 0 0; opacity: 0.95; font-size: 0.95em;">${data.tree.length} file(s) found</p>
            </div>
            <div class="file-tree-list" style="padding: 16px;">
    `;
    
    data.tree.forEach((item, index) => {
        const icon = item.type === 'file' ? '📄' : '📁';
        const fileName = item.name || item.path?.split('/').pop() || 'Unknown';
        
        html += `
            <div class="file-item-card" style="
                padding: 16px;
                margin: 12px 0;
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                border-radius: 10px;
                border-left: 5px solid #667eea;
                display: flex;
                justify-content: space-between;
                align-items: center;
                animation: fadeInUp 0.4s ease-out ${index * 0.1}s both;
                box-shadow: 0 2px 6px rgba(0,0,0,0.08);
                transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
            " onmouseover="
                this.style.transform='translateX(8px) translateY(-2px)'; 
                this.style.boxShadow='0 6px 20px rgba(102, 126, 234, 0.4)';
                this.style.borderLeftColor='#764ba2';
            " onmouseout="
                this.style.transform='translateX(0) translateY(0)'; 
                this.style.boxShadow='0 2px 6px rgba(0,0,0,0.08)';
                this.style.borderLeftColor='#667eea';
            ">
                <div style="flex: 1; display: flex; align-items: center; gap: 14px;">
                    <span style="font-size: 1.8em; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));">${icon}</span>
                    <div>
                        <strong style="font-size: 1.1em; color: #2c3e50; display: block; margin-bottom: 4px;">${fileName}</strong>
                        ${item.path ? `<span style="font-size: 0.85em; color: #7f8c8d;">📂 ${item.path}</span>` : ''}
                    </div>
                </div>
                <a href="${item.type === 'file' ? `/api/download?url=${encodeURIComponent(item.url)}` : item.url}" ${item.type === 'file' ? '' : 'target="_blank" rel="noopener noreferrer"'} style="
                    padding: 12px 24px;
                    text-decoration: none;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    border-radius: 8px;
                    font-weight: 700;
                    font-size: 0.95em;
                    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                    box-shadow: 0 3px 10px rgba(102, 126, 234, 0.4);
                    letter-spacing: 0.5px;
                " onmouseover="
                    this.style.transform='scale(1.15)'; 
                    this.style.boxShadow='0 6px 20px rgba(102, 126, 234, 0.6)';
                " onmouseout="
                    this.style.transform='scale(1)'; 
                    this.style.boxShadow='0 3px 10px rgba(102, 126, 234, 0.4)';
                ">
                    ${item.type === 'file' ? '⬇️ Download' : '🔗 Open'}
                </a>
            </div>
        `;
    });
    
    html += `
            </div>
        </div>
    `;
    
    // Append to results
    resultsContent.innerHTML += html;
}

async function exploreFileTree() {
    const folderId = treeInput.value.trim();
    
    if (!folderId) {
        showToast('Please enter a folder ID or URL', 'error');
        return;
    }
    
    setLoading(treeBtn, true);
    treeResults.innerHTML = '<p>Loading folder structure...</p>';
    
    try {
        const response = await fetch(`${API_BASE}/api/file-tree`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ id: folderId }),
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        renderFileTree(data);
        showToast('✓ Folder structure loaded', 'success');
        
    } catch (error) {
        console.error('Error loading file tree:', error);
        showToast('Failed to load folder structure. Make sure it\'s a folder and is shared.', 'error');
        treeResults.innerHTML = '<p class="result-value" style="color: var(--error-color);">Failed to load folder structure.</p>';
    } finally {
        setLoading(treeBtn, false);
    }
}

function renderFileTree(data) {
    if (!data || !data.success || !data.tree || data.tree.length === 0) {
        treeResults.innerHTML = '<p style="color: var(--text-secondary);">No files found or folder is empty.</p>';
        return;
    }
    
    let html = `
        <div class="file-tree-container" style="margin-top: 16px;">
            <div class="tree-header" style="padding: 12px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border-radius: 8px 8px 0 0;">
                <h3 style="margin: 0;">📁 ${data.repo || 'Files'}</h3>
                <p style="margin: 4px 0 0 0; opacity: 0.9; font-size: 0.9em;">${data.tree.length} item(s)</p>
            </div>
            <div class="tree-content" style="background: white; border: 2px solid #667eea; border-top: none; border-radius: 0 0 8px 8px; padding: 16px;">
    `;
    
    data.tree.forEach((item, index) => {
        const icon = item.type === 'file' ? '�' : '�';
        const fileName = item.name || item.path.split('/').pop() || 'Unknown';
        
        html += `
            <div class="tree-item" style="
                padding: 14px;
                margin: 10px 0;
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                border-radius: 8px;
                border-left: 4px solid #667eea;
                display: flex;
                justify-content: space-between;
                align-items: center;
                animation: fadeInUp 0.4s ease-out ${index * 0.08}s both;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                transition: all 0.3s ease;
            " onmouseover="this.style.transform='translateX(6px) scale(1.02)'; this.style.boxShadow='0 4px 12px rgba(102, 126, 234, 0.3)'" 
               onmouseout="this.style.transform='translateX(0) scale(1)'; this.style.boxShadow='0 2px 4px rgba(0,0,0,0.1)'">
                <div style="flex: 1; display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 1.5em;">${icon}</span>
                    <div>
                        <strong style="font-size: 1.05em; color: #2c3e50;">${fileName}</strong>
                        ${item.path ? `<div style="font-size: 0.85em; color: #7f8c8d; margin-top: 4px;">${item.path}</div>` : ''}
                    </div>
                </div>
                <a href="${item.type === 'file' ? `/api/download?url=${encodeURIComponent(item.url)}` : item.url}" ${item.type === 'file' ? '' : 'target="_blank" rel="noopener noreferrer"'} style="
                    padding: 10px 20px;
                    text-decoration: none;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    border-radius: 6px;
                    font-weight: 600;
                    font-size: 0.95em;
                    transition: all 0.3s ease;
                    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
                " onmouseover="this.style.transform='scale(1.1)'; this.style.boxShadow='0 4px 12px rgba(102, 126, 234, 0.5)'" 
                   onmouseout="this.style.transform='scale(1)'; this.style.boxShadow='0 2px 8px rgba(102, 126, 234, 0.3)'">
                    ${item.type === 'file' ? '⬇️ Download' : '🔗 Open'}
                </a>
            </div>
        `;
    });
    
    html += `
            </div>
        </div>
    `;
    
    treeResults.innerHTML = html;
}

function copyLinkToClipboard() {
    // Prefer GitHub URL (default source), fallback to Drive URL
    const urlToCopy = currentGithubUrl || currentDriveUrl;
    
    if (!urlToCopy) {
        showToast('No link to copy', 'error');
        return;
    }
    
    const source = currentGithubUrl ? 'GitHub' : 'Drive';
    
    navigator.clipboard.writeText(urlToCopy)
        .then(() => {
            showToast(`✓ ${source} link copied to clipboard!`, 'success');
        })
        .catch(() => {
            showToast('Failed to copy link', 'error');
        });
}

// Copy a specific URL (used by inline copy buttons)
function copySpecificUrl(url, source) {
    navigator.clipboard.writeText(url)
        .then(() => {
            showToast(`✓ ${source} link copied!`, 'success');
        })
        .catch(() => {
            showToast('Failed to copy link', 'error');
        });
}

// Initialize
console.log('Google Drive Checker initialized');
