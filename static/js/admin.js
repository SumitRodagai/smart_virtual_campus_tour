// Graph data structure
const campusGraph = {
    1: { 2: 13, 13: 8, 14: 6 },
    2: { 1: 13, 3: 14, 5: 18, 14: 12, 13: 14 },
    3: { 2: 14, 4: 1, 5: 14 },
    4: { 3: 1 },
    5: { 2: 18, 3: 14, 6: 10, 8: 13 },
    6: { 5: 10, 7: 1, 8: 4 },
    7: { 6: 1 },
    8: { 5: 13, 6: 4, 9: 2 },
    9: { 8: 2, 10: 1, 11: 6, 12: 4 },
    10: { 9: 1, 11: 7, 12: 4 },
    11: { 9: 6, 10: 7, 12: 5 },
    12: { 9: 4, 10: 4, 11: 5, 13: 2 },
    13: { 1: 8, 12: 2, 14: 2, 2: 14 },
    14: { 1: 6, 13: 2, 2: 12 }
};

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
    // Reset forms when closing
    const modal = document.getElementById(modalId);
    const form = modal.querySelector('form');
    if (form) form.reset();
    document.getElementById('connectionId').value = '';
}

// Close modals when clicking X
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.close').forEach(closeBtn => {
        closeBtn.addEventListener('click', function() {
            this.closest('.modal').style.display = 'none';
        });
    });
    
    window.addEventListener('click', function(event) {
        document.querySelectorAll('.modal').forEach(modal => {
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        });
    });
    
    // Load initial data
    loadUsers();
});

// Form show functions
function showAddLocationForm() {
    document.getElementById('locationForm').reset();
    document.getElementById('locationId').value = '';
    document.getElementById('locationModalTitle').textContent = 'Add New Location';
    document.getElementById('locationSubmitBtn').textContent = 'Add Location';
    showModal('addLocationModal');
}

function showEditLocationForm(location) {
    document.getElementById('locationId').value = location.id;
    document.getElementById('locationName').value = location.name;
    document.getElementById('locationDescription').value = location.description || '';
    document.getElementById('locationModalTitle').textContent = 'Edit Location';
    document.getElementById('locationSubmitBtn').textContent = 'Update Location';
    showModal('addLocationModal');
}

function showAddStepForm() {
    document.getElementById('stepForm').reset();
    document.getElementById('stepId').value = '';
    document.getElementById('stepModalTitle').textContent = 'Add New Step';
    document.getElementById('stepSubmitBtn').textContent = 'Add Step';
    loadLocationsDropdown('stepFrom');
    loadLocationsDropdown('stepTo');
    showModal('addStepModal');
}

function showEditStepForm(step) {
    document.getElementById('stepId').value = step.id;
    document.getElementById('stepOrder').value = step.step_order || 0;
    document.getElementById('stepDescription').value = step.description || '';
    document.getElementById('stepModalTitle').textContent = 'Edit Step';
    document.getElementById('stepSubmitBtn').textContent = 'Update Step';
    loadLocationsDropdown('stepFrom', step.from_location_id);
    loadLocationsDropdown('stepTo', step.to_location_id);
    showModal('addStepModal');
}

function showAddExploreForm() {
    document.getElementById('exploreForm').reset();
    document.getElementById('exploreId').value = '';
    document.getElementById('exploreModalTitle').textContent = 'Add New Explore Image';
    document.getElementById('exploreSubmitBtn').textContent = 'Add Image';
    loadLocationsDropdown('exploreLocation');
    showModal('addExploreModal');
}

function showEditExploreForm(explore) {
    document.getElementById('exploreId').value = explore.id;
    document.getElementById('exploreName').value = explore.name;
    document.getElementById('exploreDescription').value = explore.description || '';
    document.getElementById('exploreModalTitle').textContent = 'Edit Explore Image';
    document.getElementById('exploreSubmitBtn').textContent = 'Update Image';
    loadLocationsDropdown('exploreLocation', explore.location_id);
    showModal('addExploreModal');
}

function showAddConnectionForm() {
    document.getElementById('connectionForm').reset();
    document.getElementById('connectionId').value = '';
    document.getElementById('connectionModalTitle').textContent = 'Add New Connection';
    document.getElementById('connectionSubmitBtn').textContent = 'Add Connection';
    loadLocationsDropdown('connFrom');
    loadLocationsDropdown('connTo');
    showModal('addConnectionModal');
}

function showEditConnectionForm(connection) {
    document.getElementById('connectionId').value = connection.id;
    document.getElementById('connDistance').value = connection.distance || 1;
    document.getElementById('connectionModalTitle').textContent = 'Edit Connection';
    document.getElementById('connectionSubmitBtn').textContent = 'Update Connection';
    loadLocationsDropdown('connFrom', connection.from_location_id);
    loadLocationsDropdown('connTo', connection.to_location_id);
    showModal('addConnectionModal');
}

// Load locations for dropdowns
function loadLocationsDropdown(selectId, selectedId = null) {
    fetch('/api/locations')
        .then(response => response.json())
        .then(locations => {
            const select = document.getElementById(selectId);
            select.innerHTML = '<option value="">Select Location</option>';
            locations.forEach(location => {
                const option = document.createElement('option');
                option.value = location.id;
                option.textContent = `${location.id}: ${location.name}`;
                if (selectedId && location.id === selectedId) {
                    option.selected = true;
                }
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
                        <button class="btn-edit" onclick='showEditLocationForm(${JSON.stringify(location).replace(/'/g, "&apos;")})'>✏️ Edit</button>
                        <button class="btn-delete" onclick="deleteLocation(${location.id})">🗑️ Delete</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => console.error('Error loading locations:', error));
}

// Load steps
function loadSteps() {
    fetch('/api/steps')
        .then(response => response.json())
        .then(steps => {
            const tbody = document.getElementById('stepsTableBody');
            tbody.innerHTML = '';
            steps.forEach(step => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${step.id}</td>
                    <td>${step.from_name || 'N/A'}</td>
                    <td>${step.to_name || 'N/A'}</td>
                    <td>${step.image_path}</td>
                    <td>
                        <button class="btn-edit" onclick='showEditStepForm(${JSON.stringify(step).replace(/'/g, "&apos;")})'>✏️ Edit</button>
                        <button class="btn-delete" onclick="deleteStep(${step.id})">🗑️ Delete</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => console.error('Error loading steps:', error));
}

// Load explore images
function loadExploreImages() {
    fetch('/api/explore-images')
        .then(response => response.json())
        .then(images => {
            const tbody = document.getElementById('exploreTableBody');
            tbody.innerHTML = '';
            images.forEach(img => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${img.id}</td>
                    <td>${img.location_name || 'N/A'}</td>
                    <td>${img.name}</td>
                    <td>${img.description || 'No description'}</td>
                    <td>
                        <button class="btn-edit" onclick='showEditExploreForm(${JSON.stringify(img).replace(/'/g, "&apos;")})'>✏️ Edit</button>
                        <button class="btn-delete" onclick="deleteExploreImage(${img.id})">🗑️ Delete</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => console.error('Error loading explore images:', error));
}

// Load connections - now using graph data
function loadConnections() {
    fetch('/api/connections')
        .then(response => response.json())
        .then(connections => {
            const tbody = document.getElementById('connectionsTableBody');
            tbody.innerHTML = '';
            
            // Create a map of location IDs to names for display
            fetch('/api/locations')
                .then(response => response.json())
                .then(locations => {
                    const locationMap = {};
                    locations.forEach(loc => {
                        locationMap[loc.id] = loc.name;
                    });
                    
                    // Display connections from graph
                    const displayedConnections = new Set();
                    
                    Object.keys(campusGraph).forEach(fromId => {
                        const fromConnections = campusGraph[fromId];
                        Object.keys(fromConnections).forEach(toId => {
                            const connectionKey = `${Math.min(fromId, toId)}-${Math.max(fromId, toId)}`;
                            
                            if (!displayedConnections.has(connectionKey)) {
                                displayedConnections.add(connectionKey);
                                
                                const tr = document.createElement('tr');
                                tr.innerHTML = `
                                    <td>${connectionKey}</td>
                                    <td>${fromId}: ${locationMap[fromId] || 'Unknown'}</td>
                                    <td>${toId}: ${locationMap[toId] || 'Unknown'}</td>
                                    <td>${fromConnections[toId]} meters</td>
                                    <td>
                                        <button class="btn-edit" onclick='editGraphConnection(${fromId}, ${toId}, ${fromConnections[toId]})'>✏️ Edit</button>
                                        <button class="btn-delete" onclick="deleteGraphConnection(${fromId}, ${toId})">🗑️ Delete</button>
                                    </td>
                                `;
                                tbody.appendChild(tr);
                            }
                        });
                    });
                    
                    // Also show database connections that might not be in graph
                    connections.forEach(conn => {
                        const connectionKey = `${Math.min(conn.from_location_id, conn.to_location_id)}-${Math.max(conn.from_location_id, conn.to_location_id)}`;
                        if (!displayedConnections.has(connectionKey)) {
                            displayedConnections.add(connectionKey);
                            const tr = document.createElement('tr');
                            tr.innerHTML = `
                                <td>${conn.id}</td>
                                <td>${conn.from_location_id}: ${conn.from_name || 'Unknown'}</td>
                                <td>${conn.to_location_id}: ${conn.to_name || 'Unknown'}</td>
                                <td>${conn.distance} meters</td>
                                <td>
                                    <button class="btn-edit" onclick='showEditConnectionForm(${JSON.stringify(conn).replace(/'/g, "&apos;")})'>✏️ Edit</button>
                                    <button class="btn-delete" onclick="deleteConnection(${conn.id})">🗑️ Delete</button>
                                </td>
                            `;
                            tbody.appendChild(tr);
                        }
                    });
                })
                .catch(error => console.error('Error loading location names:', error));
        })
        .catch(error => console.error('Error loading connections:', error));
}

// Load feedback
function loadFeedback() {
    fetch('/api/feedback')
        .then(response => response.json())
        .then(feedbacks => {
            const tbody = document.getElementById('feedbackTableBody');
            tbody.innerHTML = '';
            feedbacks.forEach(fb => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${fb.id}</td>
                    <td>${fb.username}</td>
                    <td>⭐ ${fb.tour_rating}</td>
                    <td>${fb.comments || 'No comments'}</td>
                    <td>${new Date(fb.created_at).toLocaleDateString()}</td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => console.error('Error loading feedback:', error));
}

// Edit graph connection
function editGraphConnection(fromId, toId, distance) {
    document.getElementById('connectionId').value = `graph-${fromId}-${toId}`;
    document.getElementById('connDistance').value = distance;
    document.getElementById('connectionModalTitle').textContent = 'Edit Connection';
    document.getElementById('connectionSubmitBtn').textContent = 'Update Connection';
    loadLocationsDropdown('connFrom', parseInt(fromId));
    loadLocationsDropdown('connTo', parseInt(toId));
    showModal('addConnectionModal');
}

// Delete graph connection
function deleteGraphConnection(fromId, toId) {
    if (!confirm('Are you sure you want to delete this connection from the graph?')) return;
    
    // This would need to be handled by your backend to update the graph
    fetch('/api/graph-connections', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ from_id: fromId, to_id: toId })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            alert('Error: ' + data.error);
        } else {
            alert(data.message);
            loadConnections();
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to delete connection from graph');
    });
}

// Form submissions
document.addEventListener('DOMContentLoaded', function() {
    // Location form
    document.getElementById('locationForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        const locationId = document.getElementById('locationId').value;
        const url = locationId ? `/api/locations/${locationId}` : '/api/locations';
        const method = locationId ? 'PUT' : 'POST';
        
        fetch(url, { method: method, body: formData })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                } else {
                    alert(data.message);
                    hideModal('addLocationModal');
                    loadLocations();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Failed to save location');
            });
    });
    
    // Step form
    document.getElementById('stepForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        const stepId = document.getElementById('stepId').value;
        const url = stepId ? `/api/steps/${stepId}` : '/api/steps';
        const method = stepId ? 'PUT' : 'POST';
        
        fetch(url, { method: method, body: formData })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                } else {
                    alert(data.message);
                    hideModal('addStepModal');
                    loadSteps();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Failed to save step');
            });
    });
    
    // Explore form
    document.getElementById('exploreForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const formData = new FormData(this);
        const exploreId = document.getElementById('exploreId').value;
        const url = exploreId ? `/api/explore-images/${exploreId}` : '/api/explore-images';
        const method = exploreId ? 'PUT' : 'POST';
        
        fetch(url, { method: method, body: formData })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                } else {
                    alert(data.message);
                    hideModal('addExploreModal');
                    loadExploreImages();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Failed to save explore image');
            });
    });
    
    // Connection form
    document.getElementById('connectionForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const connectionId = document.getElementById('connectionId').value;
        const fromLocationId = parseInt(document.getElementById('connFrom').value);
        const toLocationId = parseInt(document.getElementById('connTo').value);
        const distance = parseInt(document.getElementById('connDistance').value);
        
        // Check if this is a graph connection
        if (connectionId && connectionId.startsWith('graph-')) {
            // Update graph connection
            const formData = {
                from_id: fromLocationId,
                to_id: toLocationId,
                distance: distance
            };
            
            fetch('/api/graph-connections', {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                } else {
                    alert(data.message);
                    hideModal('addConnectionModal');
                    loadConnections();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Failed to update graph connection');
            });
        } else {
            // Regular database connection
            const formData = {
                from_location_id: fromLocationId,
                to_location_id: toLocationId,
                distance: distance
            };
            const url = connectionId ? `/api/connections/${connectionId}` : '/api/connections';
            const method = connectionId ? 'PUT' : 'POST';
            
            fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                } else {
                    alert(data.message);
                    hideModal('addConnectionModal');
                    loadConnections();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Failed to save connection');
            });
        }
    });
});

// Delete functions
function deleteLocation(id) {
    if (!confirm('Are you sure you want to delete this location?')) return;
    fetch(`/api/locations/${id}`, { method: 'DELETE' })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error: ' + data.error);
            } else {
                alert(data.message);
                loadLocations();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Failed to delete location');
        });
}

function deleteStep(id) {
    if (!confirm('Are you sure you want to delete this step?')) return;
    fetch(`/api/steps/${id}`, { method: 'DELETE' })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error: ' + data.error);
            } else {
                alert(data.message);
                loadSteps();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Failed to delete step');
        });
}

function deleteExploreImage(id) {
    if (!confirm('Are you sure you want to delete this explore image?')) return;
    fetch(`/api/explore-images/${id}`, { method: 'DELETE' })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error: ' + data.error);
            } else {
                alert(data.message);
                loadExploreImages();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Failed to delete explore image');
        });
}

function deleteConnection(id) {
    if (!confirm('Are you sure you want to delete this connection?')) return;
    fetch(`/api/connections/${id}`, { method: 'DELETE' })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert('Error: ' + data.error);
            } else {
                alert(data.message);
                loadConnections();
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Failed to delete connection');
        });
}