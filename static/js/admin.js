// Tab functionality
function openTab(tabName) {
    // Hide all tab content
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show the selected tab
    document.getElementById(tabName).classList.add('active');
    event.currentTarget.classList.add('active');
    
    // Load data for the tab
    loadTabData(tabName);
}

// Modal functionality
function showModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

function hideModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Close modals when clicking X
document.querySelectorAll('.close').forEach(closeBtn => {
    closeBtn.addEventListener('click', function() {
        this.closest('.modal').style.display = 'none';
    });
});

// Close modals when clicking outside
window.addEventListener('click', function(event) {
    document.querySelectorAll('.modal').forEach(modal => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
});

// Form show functions
function showAddLocationForm() {
    showModal('addLocationModal');
}

function showAddStepForm() {
    loadLocationsDropdown('stepFrom');
    loadLocationsDropdown('stepTo');
    showModal('addStepModal');
}

function showAddExploreForm() {
    loadLocationsDropdown('exploreLocation');
    showModal('addExploreModal');
}

function showAddConnectionForm() {
    loadLocationsDropdown('connFrom');
    loadLocationsDropdown('connTo');
    showModal('addConnectionModal');
}

// Load locations for dropdowns
function loadLocationsDropdown(selectId) {
    fetch('/api/locations')
        .then(response => response.json())
        .then(locations => {
            const select = document.getElementById(selectId);
            select.innerHTML = '<option value="">Select Location</option>';
            locations.forEach(location => {
                const option = document.createElement('option');
                option.value = location.id;
                option.textContent = location.name;
                select.appendChild(option);
            });
        })
        .catch(error => console.error('Error loading locations:', error));
}

// Load tab data
function loadTabData(tabName) {
    switch(tabName) {
        case 'users':
            loadUsers();
            break;
        case 'locations':
            loadLocations();
            break;
        case 'steps':
            loadSteps();
            break;
        case 'explore':
            loadExploreImages();
            break;
        case 'connections':
            loadConnections();
            break;
        case 'feedback':
            loadFeedback();
            break;
    }
}

// Load users
function loadUsers() {
    fetch('/api/users')
        .then(response => response.json())
        .then(users => {
            const tbody = document.getElementById('usersTableBody');
            tbody.innerHTML = '';
            
            users.forEach(user => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${user.id}</td>
                    <td>${user.username}</td>
                    <td>${user.email}</td>
                    <td>${new Date(user.created_at).toLocaleDateString()}</td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => console.error('Error loading users:', error));
}

// Load locations
function loadLocations() {
    fetch('/api/locations')
        .then(response => response.json())
        .then(locations => {
            const tbody = document.getElementById('locationsTableBody');
            tbody.innerHTML = '';
            
            locations.forEach(location => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${location.id}</td>
                    <td>${location.name}</td>
                    <td>${location.description || 'No description'}</td>
                    <td>
                        <button class="btn btn-danger" onclick="deleteLocation(${location.id})">Delete</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => console.error('Error loading locations:', error));
}

// Form submissions
document.getElementById('addLocationForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const data = Object.fromEntries(formData);
    
    fetch('/api/locations', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        alert(result.message);
        hideModal('addLocationModal');
        this.reset();
        loadLocations();
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error adding location');
    });
});

document.getElementById('addStepForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    
    fetch('/api/steps', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(result => {
        alert(result.message);
        hideModal('addStepModal');
        this.reset();
        loadSteps();
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error adding step');
    });
});

document.getElementById('addExploreForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    
    fetch('/api/explore-images', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(result => {
        alert(result.message);
        hideModal('addExploreModal');
        this.reset();
        loadExploreImages();
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error adding explore image');
    });
});

document.getElementById('addConnectionForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const data = Object.fromEntries(formData);
    
    fetch('/api/connections', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        alert(result.message);
        hideModal('addConnectionModal');
        this.reset();
        loadConnections();
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error adding connection');
    });
});

// Load initial data when page loads
document.addEventListener('DOMContentLoaded', function() {
    loadUsers();
    loadLocations();
});

// Placeholder functions for other data loading
function loadSteps() {
    // Implementation for loading steps
    document.getElementById('stepsTableBody').innerHTML = '<tr><td colspan="5" style="text-align: center;">Steps data loading...</td></tr>';
}

function loadExploreImages() {
    // Implementation for loading explore images
    document.getElementById('exploreTableBody').innerHTML = '<tr><td colspan="5" style="text-align: center;">Explore images data loading...</td></tr>';
}

function loadConnections() {
    // Implementation for loading connections
    document.getElementById('connectionsTableBody').innerHTML = '<tr><td colspan="5" style="text-align: center;">Connections data loading...</td></tr>';
}

function loadFeedback() {
    // Implementation for loading feedback
    // This is already handled server-side in the template
}

function deleteLocation(locationId) {
    if (confirm('Are you sure you want to delete this location?')) {
        // Implementation for deleting location
        alert('Delete functionality would be implemented here');
    }
}