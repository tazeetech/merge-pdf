// Merge PDF Tool - Frontend JavaScript

let selectedFiles = [];
let draggedElement = null;

// File upload handling
document.getElementById('pdfInput').addEventListener('change', handleFileSelect);

// Drag and drop functionality
const uploadArea = document.getElementById('uploadArea');
uploadArea.addEventListener('dragover', handleDragOver);
uploadArea.addEventListener('drop', handleDrop);
uploadArea.addEventListener('dragleave', handleDragLeave);

function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#667eea';
    uploadArea.style.background = 'linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%)';
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#dee2e6';
    uploadArea.style.background = 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)';
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#dee2e6';
    uploadArea.style.background = 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)';
    
    const files = Array.from(e.dataTransfer.files).filter(file => 
        file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')
    );
    
    if (files.length > 0) {
        addFiles(files);
    } else {
        showError('Please drop PDF files only.');
    }
}

function handleFileSelect(e) {
    const files = Array.from(e.target.files).filter(file => 
        file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')
    );
    
    if (files.length > 0) {
        addFiles(files);
    } else {
        showError('Please select PDF files only.');
    }
}

function addFiles(files) {
    // Check total size (100MB limit)
    const totalSize = selectedFiles.reduce((sum, f) => sum + f.size, 0);
    const newFilesSize = files.reduce((sum, f) => sum + f.size, 0);
    
    if (totalSize + newFilesSize > 100 * 1024 * 1024) {
        showError('Total file size exceeds 100MB limit.');
        return;
    }
    
    // Add files to the list
    files.forEach(file => {
        if (!selectedFiles.find(f => f.name === file.name && f.size === file.size)) {
            selectedFiles.push(file);
        }
    });
    
    updateFileList();
    document.getElementById('fileList').classList.remove('d-none');
    document.getElementById('mergeSection').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
}

function updateFileList() {
    const container = document.getElementById('fileListContainer');
    container.innerHTML = '';
    
    selectedFiles.forEach((file, index) => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item mb-2 p-3';
        fileItem.draggable = true;
        fileItem.dataset.index = index;
        fileItem.style.cssText = 'background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); border-radius: 10px; border: 2px solid #dee2e6; cursor: move; transition: all 0.3s ease;';
        
        fileItem.innerHTML = `
            <div class="d-flex align-items-center justify-content-between">
                <div class="d-flex align-items-center">
                    <i class="fas fa-file-pdf text-danger me-3" style="font-size: 1.5rem;"></i>
                    <div>
                        <div class="fw-bold text-dark">${file.name}</div>
                        <small class="text-muted">${formatFileSize(file.size)}</small>
                    </div>
                </div>
                <div class="d-flex align-items-center">
                    <span class="badge bg-primary me-2">#${index + 1}</span>
                    <button class="btn btn-sm btn-outline-danger" onclick="removeFile(${index})" title="Remove">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
            </div>
        `;
        
        // Drag and drop for reordering
        fileItem.addEventListener('dragstart', handleDragStart);
        fileItem.addEventListener('dragover', handleItemDragOver);
        fileItem.addEventListener('drop', handleItemDrop);
        fileItem.addEventListener('dragend', handleDragEnd);
        
        container.appendChild(fileItem);
    });
}

function handleDragStart(e) {
    draggedElement = this;
    this.style.opacity = '0.5';
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/html', this.innerHTML);
}

function handleItemDragOver(e) {
    if (e.preventDefault) {
        e.preventDefault();
    }
    e.dataTransfer.dropEffect = 'move';
    
    if (draggedElement !== this) {
        this.style.borderColor = '#667eea';
        this.style.background = 'linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%)';
    }
    return false;
}

function handleItemDrop(e) {
    if (e.stopPropagation) {
        e.stopPropagation();
    }
    
    if (draggedElement !== this) {
        const draggedIndex = parseInt(draggedElement.dataset.index);
        const targetIndex = parseInt(this.dataset.index);
        
        // Reorder array
        const [removed] = selectedFiles.splice(draggedIndex, 1);
        selectedFiles.splice(targetIndex, 0, removed);
        
        updateFileList();
    }
    
    return false;
}

function handleDragEnd(e) {
    const items = document.querySelectorAll('.file-item');
    items.forEach(item => {
        item.style.opacity = '1';
        item.style.borderColor = '#dee2e6';
        item.style.background = 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)';
    });
    draggedElement = null;
}

function removeFile(index) {
    selectedFiles.splice(index, 1);
    if (selectedFiles.length === 0) {
        document.getElementById('fileList').classList.add('d-none');
        document.getElementById('mergeSection').classList.add('d-none');
    } else {
        updateFileList();
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function mergePDFs() {
    if (selectedFiles.length < 2) {
        showError('Please select at least 2 PDF files to merge.');
        return;
    }
    
    // Show loading
    document.getElementById('loadingSection').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
    document.getElementById('mergeBtn').disabled = true;
    
    // Create FormData
    const formData = new FormData();
    selectedFiles.forEach(file => {
        formData.append('files', file);
    });
    
    // Send merge request
    fetch('/merge', {
        method: 'POST',
        body: formData
    })
    .then(async response => {
        const contentType = response.headers.get('content-type') || '';
        
        if (contentType.includes('application/json')) {
            const data = await response.json();
            throw new Error(data.error || 'Merge failed');
        } else if (response.ok && contentType.includes('application/pdf')) {
            const blob = await response.blob();
            if (blob.size === 0) {
                throw new Error('Downloaded file is empty');
            }
            return blob;
        } else {
            throw new Error('Unexpected response format');
        }
    })
    .then(blob => {
        // Verify blob is a PDF
        const pdfBlob = new Blob([blob], { type: 'application/pdf' });
        
        // Create download link
        const url = window.URL.createObjectURL(pdfBlob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'merged.pdf';
        a.style.display = 'none';
        document.body.appendChild(a);
        a.click();
        
        // Clean up after a short delay
        setTimeout(() => {
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        }, 100);
        
        // Show success
        document.getElementById('loadingSection').classList.add('d-none');
        document.getElementById('resultSection').classList.remove('d-none');
        document.getElementById('resultInfo').textContent = 
            `Successfully merged ${selectedFiles.length} PDF file(s)!`;
        document.getElementById('downloadBtn').classList.add('d-none');
        document.getElementById('mergeBtn').disabled = false;
    })
    .catch(error => {
        console.error('Error:', error);
        showError(error.message || 'Failed to merge PDFs. Please try again.');
        document.getElementById('loadingSection').classList.add('d-none');
        document.getElementById('mergeBtn').disabled = false;
    });
}

function resetMerger() {
    selectedFiles = [];
    draggedElement = null;
    
    // Hide sections
    document.getElementById('fileList').classList.add('d-none');
    document.getElementById('mergeSection').classList.add('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
    document.getElementById('loadingSection').classList.add('d-none');
    
    // Reset form
    document.getElementById('pdfInput').value = '';
    document.getElementById('fileListContainer').innerHTML = '';
    
    document.getElementById('mergeBtn').disabled = false;
}

function showError(message) {
    document.getElementById('errorText').textContent = message;
    document.getElementById('errorSection').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('loadingSection').classList.add('d-none');
}



