from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown (if needed)

app = FastAPI(title="Notes App API", lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection
def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "notesdb"),
        user=os.getenv("DB_USER", "notesuser"),
        password=os.getenv("DB_PASSWORD", "notespass"),
        cursor_factory=RealDictCursor
    )
    return conn

# Initialize database
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Create tables
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id SERIAL PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            content TEXT NOT NULL,
            archived BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tags (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL
        )
    """)
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS note_tags (
            note_id INTEGER REFERENCES notes(id) ON DELETE CASCADE,
            tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
            PRIMARY KEY (note_id, tag_id)
        )
    """)
    
    conn.commit()
    cur.close()
    conn.close()

# Pydantic models
class NoteCreate(BaseModel):
    title: str
    content: str
    tags: List[str] = []

class NoteUpdate(BaseModel):
    title: str
    content: str
    tags: List[str] = []

class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    archived: bool
    tags: List[str]
    created_at: datetime
    updated_at: datetime

class ArchiveUpdate(BaseModel):
    archived: bool

class TagResponse(BaseModel):
    name: str
    count: int

# Helper functions
def normalize_tag(tag: str) -> str:
    """Normalize tag by stripping whitespace and converting to lowercase."""
    return tag.strip().lower()

def get_note_tags(note_id: int, cursor) -> List[str]:
    cursor.execute("""
        SELECT t.name 
        FROM tags t
        JOIN note_tags nt ON t.id = nt.tag_id
        WHERE nt.note_id = %s
        ORDER BY t.name
    """, (note_id,))
    return [row['name'] for row in cursor.fetchall()]

def set_note_tags(note_id: int, tags: List[str], cursor):
    # Remove existing tags for this note
    cursor.execute("DELETE FROM note_tags WHERE note_id = %s", (note_id,))
    
    # Add new tags
    for tag_name in tags:
        tag_name = normalize_tag(tag_name)
        if not tag_name:
            continue
            
        # Insert tag if it doesn't exist
        cursor.execute("""
            INSERT INTO tags (name) VALUES (%s)
            ON CONFLICT (name) DO NOTHING
        """, (tag_name,))
        
        # Get tag id
        cursor.execute("SELECT id FROM tags WHERE name = %s", (tag_name,))
        tag_id = cursor.fetchone()['id']
        
        # Link note and tag
        cursor.execute("""
            INSERT INTO note_tags (note_id, tag_id) VALUES (%s, %s)
            ON CONFLICT DO NOTHING
        """, (note_id, tag_id))

# API Endpoints
@app.get("/")
async def root():
    return {"message": "Notes App API", "status": "running"}

@app.get("/notes", response_model=List[NoteResponse])
async def get_notes(archived: Optional[bool] = None):
    conn = get_db_connection()
    cur = conn.cursor()
    
    query = "SELECT * FROM notes"
    params = []
    
    if archived is not None:
        query += " WHERE archived = %s"
        params.append(archived)
    
    query += " ORDER BY updated_at DESC"
    
    cur.execute(query, params)
    notes = cur.fetchall()
    
    # Add tags to each note
    for note in notes:
        note['tags'] = get_note_tags(note['id'], cur)
    
    cur.close()
    conn.close()
    
    return notes

@app.get("/notes/{note_id}", response_model=NoteResponse)
async def get_note(note_id: int):
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM notes WHERE id = %s", (note_id,))
    note = cur.fetchone()
    
    if not note:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
    
    note['tags'] = get_note_tags(note_id, cur)
    
    cur.close()
    conn.close()
    
    return note

@app.post("/notes", response_model=NoteResponse)
async def create_note(note: NoteCreate):
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO notes (title, content, archived)
        VALUES (%s, %s, FALSE)
        RETURNING id, title, content, archived, created_at, updated_at
    """, (note.title, note.content))
    
    new_note = cur.fetchone()
    note_id = new_note['id']
    
    # Set tags
    set_note_tags(note_id, note.tags, cur)
    
    conn.commit()
    
    # Get the complete note with tags
    new_note['tags'] = get_note_tags(note_id, cur)
    
    cur.close()
    conn.close()
    
    return new_note

@app.put("/notes/{note_id}", response_model=NoteResponse)
async def update_note(note_id: int, note: NoteUpdate):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Check if note exists
    cur.execute("SELECT id FROM notes WHERE id = %s", (note_id,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Update note
    cur.execute("""
        UPDATE notes
        SET title = %s, content = %s, updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        RETURNING id, title, content, archived, created_at, updated_at
    """, (note.title, note.content, note_id))
    
    updated_note = cur.fetchone()
    
    # Update tags
    set_note_tags(note_id, note.tags, cur)
    
    conn.commit()
    
    # Get complete note with tags
    updated_note['tags'] = get_note_tags(note_id, cur)
    
    cur.close()
    conn.close()
    
    return updated_note

@app.put("/notes/{note_id}/archive", response_model=NoteResponse)
async def archive_note(note_id: int, archive_data: ArchiveUpdate):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Check if note exists
    cur.execute("SELECT id FROM notes WHERE id = %s", (note_id,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Update archive status
    cur.execute("""
        UPDATE notes
        SET archived = %s, updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        RETURNING id, title, content, archived, created_at, updated_at
    """, (archive_data.archived, note_id))
    
    updated_note = cur.fetchone()
    
    conn.commit()
    
    # Get complete note with tags
    updated_note['tags'] = get_note_tags(note_id, cur)
    
    cur.close()
    conn.close()
    
    return updated_note

@app.delete("/notes/{note_id}")
async def delete_note(note_id: int):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Check if note exists
    cur.execute("SELECT id FROM notes WHERE id = %s", (note_id,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Delete note (tags will be deleted automatically due to CASCADE)
    cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
    
    conn.commit()
    cur.close()
    conn.close()
    
    return {"message": "Note deleted successfully"}

@app.get("/tags", response_model=List[TagResponse])
async def get_tags():
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT t.name, COUNT(nt.note_id) as count
        FROM tags t
        LEFT JOIN note_tags nt ON t.id = nt.tag_id
        LEFT JOIN notes n ON nt.note_id = n.id AND n.archived = FALSE
        GROUP BY t.name
        HAVING COUNT(nt.note_id) > 0
        ORDER BY count DESC, t.name
    """)
    
    tags = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return tags

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
