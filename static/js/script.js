// Grievance Management System - JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Auto-hide flash messages after 5 seconds
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(function(message) {
        setTimeout(function() {
            message.style.opacity = '0';
            setTimeout(function() {
                message.remove();
            }, 300);
        }, 5000);
    });

    // Form validation for complaint submission
    const complaintForm = document.querySelector('.complaint-form');
    if (complaintForm) {
        complaintForm.addEventListener('submit', function(e) {
            const textArea = document.getElementById('text');
            const location = document.getElementById('location');
            
            if (textArea.value.trim().length < 10) {
                e.preventDefault();
                alert('Please provide a more detailed description (at least 10 characters).');
                textArea.focus();
                return;
            }
            
            if (location.value.trim().length < 3) {
                e.preventDefault();
                alert('Please provide a valid location.');
                location.focus();
                return;
            }
        });
    }

    // Character counter for complaint text
    const complaintTextArea = document.getElementById('text');
    if (complaintTextArea) {
        const maxLength = 1000;
        const counter = document.createElement('div');
        counter.className = 'char-counter';
        counter.style.textAlign = 'right';
        counter.style.fontSize = '0.8rem';
        counter.style.color = '#666';
        counter.style.marginTop = '0.25rem';
        
        complaintTextArea.parentNode.appendChild(counter);
        
        function updateCounter() {
            const remaining = maxLength - complaintTextArea.value.length;
            counter.textContent = `${complaintTextArea.value.length}/${maxLength} characters`;
            
            if (remaining < 50) {
                counter.style.color = '#e74c3c';
            } else if (remaining < 100) {
                counter.style.color = '#f39c12';
            } else {
                counter.style.color = '#666';
            }
        }
        
        complaintTextArea.addEventListener('input', updateCounter);
        complaintTextArea.setAttribute('maxlength', maxLength);
        updateCounter();
    }

    // Image preview for complaint submission
    const imageInput = document.getElementById('image');
    if (imageInput) {
        imageInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                // Check file size (16MB limit)
                if (file.size > 16 * 1024 * 1024) {
                    alert('File size must be less than 16MB');
                    imageInput.value = '';
                    return;
                }
                
                // Check file type
                if (!file.type.startsWith('image/')) {
                    alert('Please select an image file');
                    imageInput.value = '';
                    return;
                }
                
                // Create preview
                const reader = new FileReader();
                reader.onload = function(e) {
                    let preview = document.getElementById('image-preview');
                    if (!preview) {
                        preview = document.createElement('div');
                        preview.id = 'image-preview';
                        preview.style.marginTop = '1rem';
                        imageInput.parentNode.appendChild(preview);
                    }
                    
                    preview.innerHTML = `
                        <img src="${e.target.result}" alt="Preview" style="max-width: 200px; max-height: 150px; border-radius: 4px;">
                        <button type="button" onclick="removeImagePreview()" style="display: block; margin-top: 0.5rem; padding: 0.25rem 0.5rem; background: #e74c3c; color: white; border: none; border-radius: 4px; cursor: pointer;">Remove</button>
                    `;
                };
                reader.readAsDataURL(file);
            }
        });
    }

    // Table sorting functionality
    const tables = document.querySelectorAll('.complaints-table, .admin-complaints-table');
    tables.forEach(function(table) {
        const headers = table.querySelectorAll('th');
        headers.forEach(function(header, index) {
            header.style.cursor = 'pointer';
            header.addEventListener('click', function() {
                sortTable(table, index);
            });
        });
    });

    // Auto-refresh for officer dashboard (every 30 seconds)
    if (window.location.pathname === '/officer_dashboard') {
        setInterval(function() {
            // Only refresh if no modal is open
            if (!document.getElementById('updateModal') || 
                document.getElementById('updateModal').style.display === 'none') {
                location.reload();
            }
        }, 30000);
    }

    // Search functionality for tables
    addSearchFunctionality();
});

// Remove image preview
function removeImagePreview() {
    const preview = document.getElementById('image-preview');
    const imageInput = document.getElementById('image');
    if (preview) {
        preview.remove();
    }
    if (imageInput) {
        imageInput.value = '';
    }
}

// Table sorting function
function sortTable(table, columnIndex) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    // Determine sort direction
    const header = table.querySelectorAll('th')[columnIndex];
    const isAscending = !header.classList.contains('sort-desc');
    
    // Remove existing sort classes
    table.querySelectorAll('th').forEach(th => {
        th.classList.remove('sort-asc', 'sort-desc');
    });
    
    // Add new sort class
    header.classList.add(isAscending ? 'sort-asc' : 'sort-desc');
    
    // Sort rows
    rows.sort(function(a, b) {
        const aText = a.cells[columnIndex].textContent.trim();
        const bText = b.cells[columnIndex].textContent.trim();
        
        // Try to parse as numbers first
        const aNum = parseFloat(aText);
        const bNum = parseFloat(bText);
        
        if (!isNaN(aNum) && !isNaN(bNum)) {
            return isAscending ? aNum - bNum : bNum - aNum;
        }
        
        // Try to parse as dates
        const aDate = new Date(aText);
        const bDate = new Date(bText);
        
        if (!isNaN(aDate.getTime()) && !isNaN(bDate.getTime())) {
            return isAscending ? aDate - bDate : bDate - aDate;
        }
        
        // Default to string comparison
        return isAscending ? 
            aText.localeCompare(bText) : 
            bText.localeCompare(aText);
    });
    
    // Reorder rows in DOM
    rows.forEach(row => tbody.appendChild(row));
}

// Add search functionality to tables
function addSearchFunctionality() {
    const tables = document.querySelectorAll('.complaints-table, .admin-complaints-table');
    
    tables.forEach(function(table) {
        // Create search input
        const searchContainer = document.createElement('div');
        searchContainer.className = 'table-search';
        searchContainer.style.marginBottom = '1rem';
        searchContainer.innerHTML = `
            <input type="text" placeholder="Search complaints..." style="padding: 0.5rem; border: 1px solid #ddd; border-radius: 4px; width: 300px; max-width: 100%;">
        `;
        
        table.parentNode.insertBefore(searchContainer, table);
        
        const searchInput = searchContainer.querySelector('input');
        searchInput.addEventListener('input', function() {
            filterTable(table, this.value);
        });
    });
}

// Filter table based on search term
function filterTable(table, searchTerm) {
    const tbody = table.querySelector('tbody');
    const rows = tbody.querySelectorAll('tr');
    
    rows.forEach(function(row) {
        const text = row.textContent.toLowerCase();
        const matches = text.includes(searchTerm.toLowerCase());
        row.style.display = matches ? '' : 'none';
    });
}

// Utility function to format dates
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
}

// Utility function to get status color
function getStatusColor(status) {
    switch (status.toLowerCase()) {
        case 'pending':
            return '#f39c12';
        case 'in progress':
            return '#3498db';
        case 'resolved':
            return '#27ae60';
        default:
            return '#95a5a6';
    }
}

// Utility function to get priority color
function getPriorityColor(priority) {
    switch (priority.toLowerCase()) {
        case 'high':
            return '#e74c3c';
        case 'medium':
            return '#f39c12';
        case 'low':
            return '#3498db';
        default:
            return '#95a5a6';
    }
}

// Add CSS for sort indicators
const style = document.createElement('style');
style.textContent = `
    .sort-asc::after {
        content: ' ↑';
        color: #3498db;
    }
    
    .sort-desc::after {
        content: ' ↓';
        color: #3498db;
    }
    
    .table-search input:focus {
        outline: none;
        border-color: #3498db;
        box-shadow: 0 0 0 2px rgba(52, 152, 219, 0.2);
    }
`;
document.head.appendChild(style);