/**
 * Image Classifier Frontend Application
 *
 * This script handles all client-side functionality including:
 * - File upload (drag-and-drop and browse)
 * - Image validation and preview
 * - API communication with backend
 * - Display of classification results and cost
 * - Error handling and UI state management
 */

// =================================
// Application State
// =================================

const state = {
    currentFile: null,
    currentImage: null,
    isProcessing: false
};

// API Configuration
const API_BASE_URL = 'http://localhost:5001';
const API_ENDPOINTS = {
    classify: `${API_BASE_URL}/api/classify`,
    health: `${API_BASE_URL}/api/health`
};

// =================================
// Initialization
// =================================

/**
 * Initialize the application when DOM is fully loaded.
 * Sets up all event listeners and initializes state.
 */
document.addEventListener('DOMContentLoaded', initializeApp);

function initializeApp() {
    console.log('Image Classifier initialized');

    // Get DOM elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const classifyBtn = document.getElementById('classify-btn');
    const cancelBtn = document.getElementById('cancel-btn');
    const classifyAnotherBtn = document.getElementById('classify-another');
    const dismissErrorBtn = document.getElementById('dismiss-error');

    // Drag and drop events
    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', handleDrop);
    dropZone.addEventListener('click', () => fileInput.click());

    // File selection events
    browseBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });
    fileInput.addEventListener('change', handleFileSelect);

    // Button events
    classifyBtn.addEventListener('click', classifyImage);
    cancelBtn.addEventListener('click', resetApp);
    classifyAnotherBtn.addEventListener('click', resetApp);
    dismissErrorBtn.addEventListener('click', hideError);

    // Check backend health on startup
    checkBackendHealth();
}

// =================================
// Drag and Drop Handlers
// =================================

/**
 * Handle dragover event to show drop zone is ready.
 * @param {DragEvent} e - Drag event
 */
function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.add('drag-over');
}

/**
 * Handle dragleave event to remove drop zone highlight.
 * @param {DragEvent} e - Drag event
 */
function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.remove('drag-over');
}

/**
 * Handle drop event to process dropped files.
 * @param {DragEvent} e - Drop event
 */
function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.remove('drag-over');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        const file = files[0];
        validateAndPreviewFile(file);
    }
}

// =================================
// File Selection and Validation
// =================================

/**
 * Handle file selection from file input.
 * @param {Event} event - Change event from file input
 */
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        validateAndPreviewFile(file);
    }
}

/**
 * Validate file and show preview if valid.
 * @param {File} file - Selected file to validate
 */
function validateAndPreviewFile(file) {
    console.log('Validating file:', file.name);

    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif'];
    if (!validTypes.includes(file.type)) {
        showError('Invalid file type. Please upload JPEG, PNG, or GIF images.');
        return;
    }

    // Validate file size (5MB = 5,242,880 bytes)
    if (file.size > 5242880) {
        const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
        showError(`File size (${sizeMB} MB) exceeds 5MB limit.`);
        return;
    }

    // Store file
    state.currentFile = file;

    // Read and display preview
    const reader = new FileReader();
    reader.onload = (e) => {
        state.currentImage = e.target.result;
        displayPreview(file, e.target.result);
    };
    reader.onerror = () => {
        showError('Failed to read file. Please try again.');
    };
    reader.readAsDataURL(file);
}

// =================================
// Image Preview
// =================================

/**
 * Display image preview with metadata.
 * @param {File} file - File object
 * @param {string} dataUrl - Base64 data URL of image
 */
function displayPreview(file, dataUrl) {
    console.log('Displaying preview for:', file.name);

    // Hide upload section, show preview section
    document.getElementById('upload-section').classList.add('hidden');
    document.getElementById('preview-section').classList.remove('hidden');

    // Display image
    const previewImg = document.getElementById('preview-image');
    previewImg.src = dataUrl;

    // Display filename
    document.getElementById('filename').textContent = file.name;

    // Display file size
    document.getElementById('filesize').textContent = formatFileSize(file.size);

    // Get and display image dimensions
    const img = new Image();
    img.onload = () => {
        document.getElementById('dimensions').textContent = `${img.width} x ${img.height}`;
    };
    img.src = dataUrl;
}

// =================================
// Image Classification
// =================================

/**
 * Classify image by sending to backend API.
 * Displays loading state during processing.
 */
async function classifyImage() {
    if (state.isProcessing || !state.currentImage) {
        console.warn('Classification already in progress or no image selected');
        return;
    }

    console.log('Starting image classification...');

    state.isProcessing = true;
    showLoading(true);
    hideError();

    try {
        // Extract base64 data (remove data URL prefix)
        const base64Data = state.currentImage.split(',')[1];
        const mimeType = state.currentFile.type;

        console.log('Sending request to API...', {
            mime_type: mimeType,
            size: base64Data.length
        });

        // Make API request
        const response = await fetch(API_ENDPOINTS.classify, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                image: base64Data,
                mime_type: mimeType
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || `API error: ${response.status}`);
        }

        console.log('Classification successful:', data);

        // Display results
        displayResults(data);

    } catch (error) {
        console.error('Classification error:', error);
        showError(`Classification failed: ${error.message}. Please ensure the backend server is running on ${API_BASE_URL}`);
    } finally {
        state.isProcessing = false;
        showLoading(false);
    }
}

// =================================
// Results Display
// =================================

/**
 * Display classification results on the page.
 * @param {Object} data - Classification response data from API
 */
function displayResults(data) {
    console.log('Displaying results');

    // Hide preview section, show results section
    document.getElementById('preview-section').classList.add('hidden');
    document.getElementById('results-section').classList.remove('hidden');

    // Display cost (PROMINENT - Critical Requirement)
    document.getElementById('cost-display').textContent = data.cost.formatted_cost;
    document.getElementById('token-details').textContent =
        `${data.cost.input_tokens} input + ${data.cost.output_tokens} output tokens`;
    document.getElementById('model-used').textContent =
        `Model: ${data.cost.model_used.includes('haiku') ? 'Claude 3.5 Haiku' : data.cost.model_used}`;

    // Display classification results
    const classification = data.classification;

    document.getElementById('primary-object').textContent =
        classification.primary_object || 'Unknown';

    document.getElementById('details').textContent =
        classification.details || 'No details available';

    document.getElementById('scene-context').textContent =
        classification.scene_context || 'No context information available';

    // Display confidence with appropriate styling
    const confidenceElement = document.getElementById('confidence');
    confidenceElement.textContent = classification.confidence || 'Medium';
    confidenceElement.className = 'result-badge';

    // Add confidence-specific styling
    const confidence = classification.confidence?.toLowerCase() || 'medium';
    if (confidence === 'high') {
        confidenceElement.style.background = '#28a745';
    } else if (confidence === 'medium') {
        confidenceElement.style.background = '#ffc107';
        confidenceElement.style.color = '#333';
    } else {
        confidenceElement.style.background = '#dc3545';
    }

    // Display object count
    document.getElementById('object-count').textContent = classification.object_count || 1;

    // Display attributes
    const attributesList = document.getElementById('attributes-list');
    attributesList.innerHTML = '';

    if (classification.attributes && classification.attributes.length > 0) {
        classification.attributes.forEach(attr => {
            const li = document.createElement('li');
            li.textContent = attr;
            attributesList.appendChild(li);
        });
    } else {
        const li = document.createElement('li');
        li.textContent = 'No specific attributes identified';
        attributesList.appendChild(li);
    }

    // Scroll to results
    document.getElementById('results-section').scrollIntoView({
        behavior: 'smooth',
        block: 'start'
    });
}

// =================================
// Error Handling
// =================================

/**
 * Show error message to user.
 * @param {string} message - Error message to display
 */
function showError(message) {
    console.error('Error:', message);

    const errorSection = document.getElementById('error-section');
    const errorMessage = document.getElementById('error-message');

    errorMessage.textContent = message;
    errorSection.classList.remove('hidden');

    // Auto-dismiss after 10 seconds
    setTimeout(() => {
        errorSection.classList.add('hidden');
    }, 10000);
}

/**
 * Hide error message.
 */
function hideError() {
    document.getElementById('error-section').classList.add('hidden');
}

// =================================
// Loading State
// =================================

/**
 * Show or hide loading spinner.
 * @param {boolean} show - Whether to show loading state
 */
function showLoading(show) {
    document.getElementById('loading').classList.toggle('hidden', !show);

    if (show) {
        // Hide other sections when loading
        document.getElementById('preview-section').classList.add('hidden');
    }
}

// =================================
// App Reset
// =================================

/**
 * Reset application to initial state.
 * Clears all data and returns to upload screen.
 */
function resetApp() {
    console.log('Resetting application');

    // Clear state
    state.currentFile = null;
    state.currentImage = null;
    state.isProcessing = false;

    // Clear file input
    document.getElementById('file-input').value = '';

    // Hide all sections except upload
    document.getElementById('results-section').classList.add('hidden');
    document.getElementById('preview-section').classList.add('hidden');
    document.getElementById('loading').classList.add('hidden');
    document.getElementById('upload-section').classList.remove('hidden');

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// =================================
// Utility Functions
// =================================

/**
 * Format file size in bytes to human-readable string.
 * @param {number} bytes - File size in bytes
 * @returns {string} Formatted file size (e.g., '1.2 MB')
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * Check if backend API is accessible.
 * Logs result to console for debugging.
 */
async function checkBackendHealth() {
    try {
        const response = await fetch(API_ENDPOINTS.health);
        const data = await response.json();
        console.log('Backend health check:', data.status);
    } catch (error) {
        console.warn('Backend health check failed. Please ensure server is running on', API_BASE_URL);
        console.warn('Error:', error.message);
    }
}

// =================================
// Global Error Handler
// =================================

/**
 * Handle uncaught errors globally.
 */
window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
    showError('An unexpected error occurred. Please refresh the page and try again.');
});

/**
 * Handle unhandled promise rejections.
 */
window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason);
    showError('An unexpected error occurred. Please refresh the page and try again.');
});

// =================================
// Export for debugging (optional)
// =================================

// Expose state for debugging in console
window.debugState = state;
console.log('Debug: Access application state via window.debugState');
