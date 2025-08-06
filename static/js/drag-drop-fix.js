// Fixed Drag and Drop functionality for Building Defect Detector
// This file contains the corrected JavaScript for file upload

document.addEventListener('DOMContentLoaded', function() {
    console.log('Initializing drag and drop functionality...');
    
    // Get all required elements
    const uploadArea = document.getElementById('upload-area');
    const fileUpload = document.getElementById('file-upload');
    const filePreview = document.getElementById('file-preview');
    const analyzeBtn = document.getElementById('analyze-btn');
    
    if (!uploadArea) {
        console.error('Upload area not found!');
        return;
    }
    
    console.log('Upload area found, setting up drag and drop...');
    
    // Prevent default drag behaviors
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    // Highlight drop area when item is dragged over it
    function highlight(e) {
        uploadArea.classList.add('drag-over');
        uploadArea.style.transform = 'scale(1.02)';
        uploadArea.style.borderColor = '#007bff';
        uploadArea.style.backgroundColor = '#f8f9ff';
        console.log('Drag highlight activated');
    }
    
    // Remove highlight when item is dragged away
    function unhighlight(e) {
        uploadArea.classList.remove('drag-over');
        uploadArea.style.transform = 'scale(1)';
        uploadArea.style.borderColor = '#dee2e6';
        uploadArea.style.backgroundColor = '#ffffff';
        console.log('Drag highlight removed');
    }
    
    // Handle dropped files
    function handleDrop(e) {
        console.log('File dropped!');
        preventDefaults(e);
        
        const dt = e.dataTransfer;
        const files = dt.files;
        
        if (files && files.length > 0) {
            console.log('Files detected:', files.length);
            
            // Set the files to the file input
            fileUpload.files = files;
            
            // Handle the file selection
            handleFileSelection(files[0]);
        } else {
            console.log('No files detected in drop');
        }
    }
    
    // Handle file selection (both drag-drop and click)
    function handleFileSelection(file) {
        console.log('File selected:', file.name, 'Size:', file.size, 'Type:', file.type);
        
        // Validate file type
        const allowedTypes = ['.pdf', '.docx', '.doc', '.txt'];
        let fileExtension = '.' + file.name.split('.').pop().toLowerCase();
        
        if (!allowedTypes.includes(fileExtension)) {
            alert('Please select a valid file type: PDF, DOCX, DOC, or TXT');
            return;
        }
        
        // Validate file size (16MB limit)
        let maxSize = 16 * 1024 * 1024; // 16MB in bytes
        if (file.size > maxSize) {
            alert('File size must be less than 16MB');
            return;
        }
        
        // Show file preview
        showFilePreview(file);
        
        // Enable analyze button
        if (analyzeBtn) {
            analyzeBtn.disabled = false;
            analyzeBtn.classList.add('btn-ready');
            analyzeBtn.innerHTML = '<i class="fas fa-search me-2"></i>Analyze Document';
        }
    }
    
    // Show file preview
    function showFilePreview(file) {
        if (!filePreview) return;
        
        const fileSize = (file.size / 1024 / 1024).toFixed(2);
        const fileIcon = getFileIcon(file.name);
        
        filePreview.innerHTML = `
            <div class="file-preview-item">
                <div class="file-icon">
                    <i class="${fileIcon}"></i>
                </div>
                <div class="file-info">
                    <div class="file-name">${file.name}</div>
                    <div class="file-size">${fileSize} MB</div>
                </div>
                <div class="file-status">
                    <i class="fas fa-check-circle text-success"></i>
                </div>
            </div>
        `;
        filePreview.style.display = 'block';
    }
    
    // Get appropriate icon for file type
    function getFileIcon(filename) {
        const extension = filename.split('.').pop().toLowerCase();
        switch (extension) {
            case 'pdf': return 'fas fa-file-pdf text-danger';
            case 'docx':
            case 'doc': return 'fas fa-file-word text-primary';
            case 'txt': return 'fas fa-file-alt text-secondary';
            default: return 'fas fa-file text-muted';
        }
    }
    
    // Add all event listeners
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });
    
    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, highlight, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, unhighlight, false);
    });
    
    // Handle drop
    uploadArea.addEventListener('drop', handleDrop, false);
    
    // Handle click to browse
    uploadArea.addEventListener('click', function(e) {
        e.preventDefault();
        e.stopPropagation();
        console.log('Upload area clicked');
        if (fileUpload) {
            fileUpload.click();
        }
    });
    
    // Handle file input change
    if (fileUpload) {
        fileUpload.addEventListener('change', function(e) {
            console.log('File input changed');
            if (this.files && this.files.length > 0) {
                handleFileSelection(this.files[0]);
            }
        });
    }
    
    console.log('Drag and drop setup complete!');
});

// Add CSS for drag over state
const style = document.createElement('style');
style.textContent = `
    .upload-area.drag-over {
        border-color: #007bff !important;
        background-color: #f8f9ff !important;
        transform: scale(1.02) !important;
        transition: all 0.3s ease !important;
    }
    
    .file-preview-item {
        display: flex;
        align-items: center;
        padding: 1rem;
        background: #f8f9fa;
        border-radius: 8px;
        margin-top: 1rem;
    }
    
    .file-icon {
        font-size: 2rem;
        margin-right: 1rem;
    }
    
    .file-info {
        flex: 1;
    }
    
    .file-name {
        font-weight: 600;
        color: #333;
    }
    
    .file-size {
        color: #666;
        font-size: 0.9rem;
    }
    
    .file-status {
        font-size: 1.5rem;
    }
`;
document.head.appendChild(style);
