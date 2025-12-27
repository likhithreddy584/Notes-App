// API Configuration
// Use relative URL or environment-based URL
const API_BASE_URL = window.location.hostname === 'localhost' 
    ? 'http://localhost:8000' 
    : `http://${window.location.hostname}:8000`;

// State Management
let currentNotes = [];
let allTags = [];
let showArchived = false;
let selectedTags = new Set();
let searchQuery = '';
let editingNoteId = null;

// DOM Elements
const notesGrid = document.getElementById('notesGrid');
const noteModal = document.getElementById('noteModal');
const noteForm = document.getElementById('noteForm');
const newNoteBtn = document.getElementById('newNoteBtn');
const toggleArchiveBtn = document.getElementById('toggleArchiveBtn');
const searchInput = document.getElementById('searchInput');
const tagFiltersContainer = document.getElementById('tagFilters');
const closeModalBtns = document.querySelectorAll('.close-btn, .cancel-btn');

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    loadNotes();
    loadTags();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    newNoteBtn.addEventListener('click', openNewNoteModal);
    noteForm.addEventListener('submit', handleFormSubmit);
    toggleArchiveBtn.addEventListener('click', toggleArchivedView);
    searchInput.addEventListener('input', handleSearch);
    
    closeModalBtns.forEach(btn => {
        btn.addEventListener('click', closeModal);
    });

    noteModal.addEventListener('click', (e) => {
        if (e.target === noteModal) {
            closeModal();
        }
    });
}

// API Functions
async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API request failed:', error);
        alert('An error occurred. Please make sure the backend server is running.');
        throw error;
    }
}

async function loadNotes() {
    try {
        const endpoint = showArchived ? '/notes?archived=true' : '/notes?archived=false';
        currentNotes = await apiRequest(endpoint);
        renderNotes();
    } catch (error) {
        console.error('Failed to load notes:', error);
    }
}

async function loadTags() {
    try {
        allTags = await apiRequest('/tags');
        renderTagFilters();
    } catch (error) {
        console.error('Failed to load tags:', error);
    }
}

async function createNote(noteData) {
    return await apiRequest('/notes', {
        method: 'POST',
        body: JSON.stringify(noteData)
    });
}

async function updateNote(id, noteData) {
    return await apiRequest(`/notes/${id}`, {
        method: 'PUT',
        body: JSON.stringify(noteData)
    });
}

async function deleteNote(id) {
    return await apiRequest(`/notes/${id}`, {
        method: 'DELETE'
    });
}

async function toggleArchiveNote(id, archived) {
    return await apiRequest(`/notes/${id}/archive`, {
        method: 'PUT',
        body: JSON.stringify({ archived })
    });
}

// UI Functions
function renderNotes() {
    let filteredNotes = currentNotes;

    // Apply search filter
    if (searchQuery) {
        filteredNotes = filteredNotes.filter(note => 
            note.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
            note.content.toLowerCase().includes(searchQuery.toLowerCase())
        );
    }

    // Apply tag filter
    if (selectedTags.size > 0) {
        filteredNotes = filteredNotes.filter(note => 
            note.tags.some(tag => selectedTags.has(tag))
        );
    }

    notesGrid.innerHTML = '';

    if (filteredNotes.length === 0) {
        notesGrid.innerHTML = `
            <div class="empty-state">
                <h3>No notes found</h3>
                <p>${showArchived ? 'No archived notes yet.' : 'Create your first note to get started!'}</p>
            </div>
        `;
        return;
    }

    filteredNotes.forEach(note => {
        const noteCard = createNoteCard(note);
        notesGrid.appendChild(noteCard);
    });
}

function createNoteCard(note) {
    const card = document.createElement('div');
    card.className = `note-card ${note.archived ? 'archived' : ''}`;
    
    const tagsHTML = note.tags.map(tag => `<span class="tag">${tag}</span>`).join('');
    const date = new Date(note.updated_at || note.created_at).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });

    card.innerHTML = `
        <div class="note-header">
            <h3 class="note-title">${escapeHtml(note.title)}</h3>
        </div>
        <p class="note-content">${escapeHtml(note.content)}</p>
        <div class="note-tags">${tagsHTML}</div>
        <div class="note-actions">
            <button class="btn btn-primary" onclick="editNote(${note.id})">Edit</button>
            <button class="btn ${note.archived ? 'btn-success' : 'btn-warning'}" onclick="toggleArchive(${note.id}, ${!note.archived})">
                ${note.archived ? 'Unarchive' : 'Archive'}
            </button>
            <button class="btn btn-danger" onclick="confirmDelete(${note.id})">Delete</button>
        </div>
        <div class="note-date">${note.archived ? 'Archived' : 'Updated'}: ${date}</div>
    `;

    return card;
}

function renderTagFilters() {
    tagFiltersContainer.innerHTML = '';
    
    if (allTags.length === 0) {
        return;
    }

    allTags.forEach(tag => {
        const tagElement = document.createElement('span');
        tagElement.className = `tag-filter ${selectedTags.has(tag.name) ? 'active' : ''}`;
        tagElement.textContent = `${tag.name} (${tag.count})`;
        tagElement.onclick = () => toggleTagFilter(tag.name);
        tagFiltersContainer.appendChild(tagElement);
    });
}

function toggleTagFilter(tagName) {
    if (selectedTags.has(tagName)) {
        selectedTags.delete(tagName);
    } else {
        selectedTags.add(tagName);
    }
    renderTagFilters();
    renderNotes();
}

function openNewNoteModal() {
    editingNoteId = null;
    document.getElementById('modalTitle').textContent = 'New Note';
    document.getElementById('noteId').value = '';
    document.getElementById('noteTitle').value = '';
    document.getElementById('noteContent').value = '';
    document.getElementById('noteTags').value = '';
    noteModal.classList.add('active');
}

function closeModal() {
    noteModal.classList.remove('active');
    editingNoteId = null;
}

async function editNote(id) {
    const note = currentNotes.find(n => n.id === id);
    if (!note) return;

    editingNoteId = id;
    document.getElementById('modalTitle').textContent = 'Edit Note';
    document.getElementById('noteId').value = id;
    document.getElementById('noteTitle').value = note.title;
    document.getElementById('noteContent').value = note.content;
    document.getElementById('noteTags').value = note.tags.join(', ');
    noteModal.classList.add('active');
}

async function handleFormSubmit(e) {
    e.preventDefault();

    const title = document.getElementById('noteTitle').value.trim();
    const content = document.getElementById('noteContent').value.trim();
    const tagsInput = document.getElementById('noteTags').value.trim();
    
    const tags = tagsInput
        .split(',')
        .map(tag => tag.trim())
        .filter(tag => tag.length > 0);

    const noteData = { title, content, tags };

    try {
        if (editingNoteId) {
            await updateNote(editingNoteId, noteData);
        } else {
            await createNote(noteData);
        }

        closeModal();
        await loadNotes();
        await loadTags();
    } catch (error) {
        console.error('Failed to save note:', error);
    }
}

async function confirmDelete(id) {
    if (confirm('Are you sure you want to delete this note?')) {
        try {
            await deleteNote(id);
            await loadNotes();
            await loadTags();
        } catch (error) {
            console.error('Failed to delete note:', error);
        }
    }
}

async function toggleArchive(id, archived) {
    try {
        await toggleArchiveNote(id, archived);
        await loadNotes();
    } catch (error) {
        console.error('Failed to toggle archive:', error);
    }
}

function toggleArchivedView() {
    showArchived = !showArchived;
    toggleArchiveBtn.textContent = showArchived ? 'Show Active' : 'Show Archived';
    selectedTags.clear();
    loadNotes();
}

function handleSearch(e) {
    searchQuery = e.target.value.trim();
    renderNotes();
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
