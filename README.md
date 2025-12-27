# 📝 Notes App with Tags

A modern, full-stack notes application with tag management and archiving capabilities. Built with vanilla JavaScript for the frontend and FastAPI + PostgreSQL for the backend.

## Screenshot

![app](app.png)

## Features

- **CRUD Operations**: Create, Read, Update, and Delete notes
- **Tag Management**: Attach and detach multiple tags to notes
- **Archive System**: Archive and unarchive notes
- **Search Functionality**: Search notes by title or content
- **Tag Filtering**: Filter notes by tags
- **Responsive Design**: Mobile-friendly interface
- **Real-time Updates**: Dynamic UI updates without page reloads

## Quick Start

### Prerequisites

- Docker
- Docker Compose

### Running the Application

1. Clone the repository:

```bash
git clone https://github.com/likhithreddy584/Notes-App.git
cd Notes-App
```

2. Start the application with a single command:

```bash
docker-compose up --build
```

3. Access the application:
   - **Frontend**: http://localhost
   - **Backend API**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/docs

4. To stop the application:

```bash
docker-compose down
```

5. To stop and remove all data:

```bash
docker-compose down -v
```

## Project Structure

```
Notes-App/
├── index.html          # Frontend HTML structure
├── style.css           # Frontend styling
├── main.js             # Frontend JavaScript logic
├── main.py             # Backend FastAPI application
├── requirements.txt    # Python dependencies
├── Dockerfile          # Backend container configuration
├── docker-compose.yml  # Multi-container orchestration
└── README.md           # Project documentation
```

## API Endpoints

### Notes

- `GET /notes` - Get all notes (optional: `?archived=true/false`)
- `GET /notes/{id}` - Get a specific note
- `POST /notes` - Create a new note
- `PUT /notes/{id}` - Update a note
- `PUT /notes/{id}/archive` - Archive/unarchive a note
- `DELETE /notes/{id}` - Delete a note

### Tags

- `GET /tags` - Get all tags with usage count

### Request/Response Examples

**Create Note:**
```json
POST /notes
{
  "title": "My Note",
  "content": "This is the content",
  "tags": ["work", "important"]
}
```

**Update Note:**
```json
PUT /notes/1
{
  "title": "Updated Note",
  "content": "Updated content",
  "tags": ["personal"]
}
```

**Archive Note:**
```json
PUT /notes/1/archive
{
  "archived": true
}
```

## Technical Architecture

### Frontend
- **Pure Vanilla JavaScript**: No frameworks, just modern ES6+ JavaScript
- **Responsive CSS**: Custom CSS with CSS Grid and Flexbox
- **Modern HTML5**: Semantic HTML structure

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Robust relational database
- **Plain SQL**: Direct SQL queries (no ORM)
- **Psycopg2**: PostgreSQL adapter for Python

### Infrastructure
- **Docker**: Containerized application
- **Docker Compose**: Multi-container orchestration
- **Nginx**: Static file serving for frontend

## React.js vs Vanilla JavaScript: Maintenance & Performance Comparison

### Why We Used Vanilla JavaScript

This project intentionally uses vanilla JavaScript to demonstrate fundamental web development concepts. However, as applications grow, frameworks like React.js provide significant advantages:

### Maintenance Advantages of React.js

#### 1. **Component Reusability**
- **Vanilla JS Challenge**: In our app, the note card creation logic is embedded in a function. If we need similar cards elsewhere, we'd duplicate code.
```javascript
// Vanilla JS - Must recreate or copy-paste
function createNoteCard(note) {
  const card = document.createElement('div');
  card.innerHTML = `...`; // Complex template
  return card;
}
```

- **React Solution**: Components are reusable modules
```jsx
// React - Import and reuse anywhere
<NoteCard note={note} onEdit={handleEdit} onDelete={handleDelete} />
```

#### 2. **State Management**
- **Vanilla JS Challenge**: Our app uses global variables (`currentNotes`, `allTags`, etc.) that can be modified anywhere, making bugs hard to track.
```javascript
let currentNotes = [];  // Can be modified anywhere
let allTags = [];       // Hard to track changes
let showArchived = false;
```

- **React Solution**: Centralized state with hooks and state management libraries
```jsx
const [notes, setNotes] = useState([]);  // Clear state updates
const [tags, setTags] = useState([]);    // Predictable changes
```

#### 3. **Code Organization**
- **Vanilla JS Challenge**: As the app grows, all logic stays in one file, making it harder to navigate.
- **React Solution**: Natural separation into components (`NoteCard.jsx`, `TagFilter.jsx`, `Modal.jsx`), each with its own logic.

#### 4. **Template Management**
- **Vanilla JS Challenge**: HTML templates are strings, prone to errors and hard to maintain.
```javascript
card.innerHTML = `<div class="note-card ${note.archived ? 'archived' : ''}">...</div>`;
```

- **React Solution**: JSX provides syntax checking and better tooling support.
```jsx
<div className={`note-card ${note.archived ? 'archived' : ''}`}>...</div>
```

#### 5. **Testing**
- **Vanilla JS Challenge**: Testing DOM manipulation requires complex setup.
- **React Solution**: Component testing with Jest and React Testing Library is straightforward.

### Performance Advantages of React.js

#### 1. **Virtual DOM**
- **Vanilla JS Issue**: In our app, every update re-renders the entire notes grid:
```javascript
function renderNotes() {
  notesGrid.innerHTML = ''; // Destroys ALL elements
  filteredNotes.forEach(note => {
    const noteCard = createNoteCard(note);
    notesGrid.appendChild(noteCard); // Recreates ALL elements
  });
}
```
This is inefficient when only one note changes.

- **React Solution**: Virtual DOM diffs changes and only updates what changed:
```jsx
// React automatically determines minimal DOM updates
return notes.map(note => <NoteCard key={note.id} note={note} />);
```

#### 2. **Efficient Re-renders**
- **Vanilla JS Issue**: No built-in optimization. Every action triggers manual DOM manipulation.
- **React Solution**: Memoization, `useMemo`, `useCallback`, and `React.memo` prevent unnecessary renders.

#### 3. **Bundle Size & Code Splitting**
- **Vanilla JS**: Our app loads everything upfront (though it's small now).
- **React Solution**: Code splitting and lazy loading for larger applications:
```jsx
const NoteEditor = lazy(() => import('./NoteEditor'));
```

#### 4. **Development Speed vs Runtime Performance**
- **Vanilla JS**: Faster initial load for small apps like this (no framework overhead).
- **React**: Better performance as complexity grows due to optimization techniques.

### When to Choose What?

**Use Vanilla JavaScript when:**
- Building small, simple applications (like this one)
- Learning fundamental web development
- Maximum control with minimal dependencies
- Extremely performance-sensitive scenarios with small scope

**Use React.js when:**
- Building medium to large applications
- Need team collaboration (better code organization)
- Frequent UI updates and complex state
- Leveraging ecosystem (React Router, Redux, etc.)
- Long-term maintenance is critical

### Real-World Maintenance Example

**Scenario**: Add a "Share Note" feature

**Vanilla JS Approach:**
1. Modify `createNoteCard()` to add share button
2. Add new global event handler
3. Update multiple functions that reference notes
4. Risk breaking existing functionality
5. Test entire app manually

**React Approach:**
1. Update `NoteCard` component
2. Pass share handler as prop
3. Component isolation reduces regression risk
4. Unit test the component
5. Other components unaffected

### Conclusion

This app demonstrates that vanilla JavaScript is perfectly capable for simple applications. However, as requirements grow (team size, features, users), React.js provides:

- **Better Maintainability**: Through component architecture and clear state management
- **Improved Performance**: Via Virtual DOM and built-in optimizations
- **Developer Experience**: Better tooling, debugging, and ecosystem support
- **Scalability**: Easier to extend and refactor large codebases

The choice depends on your project's complexity, team size, and long-term goals. For learning and simple projects, vanilla JavaScript is excellent. For production applications with growth potential, React.js is often the better choice.

## Development

### Local Development (Without Docker)

1. **Setup PostgreSQL:**
```bash
# Install PostgreSQL and create database
createdb notesdb
```

2. **Setup Backend:**
```bash
pip install -r requirements.txt
export DB_HOST=localhost
export DB_NAME=notesdb
export DB_USER=your_user
export DB_PASSWORD=your_password
python main.py
```

3. **Setup Frontend:**
- Open `index.html` in a browser
- Or use a local server: `python -m http.server 8080`
- Update `API_BASE_URL` in `main.js` if needed

### Database Schema

```sql
-- Notes table
CREATE TABLE notes (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    archived BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tags table
CREATE TABLE tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL
);

-- Junction table for many-to-many relationship
CREATE TABLE note_tags (
    note_id INTEGER REFERENCES notes(id) ON DELETE CASCADE,
    tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (note_id, tag_id)
);
```