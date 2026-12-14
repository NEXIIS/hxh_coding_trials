/** Notes panel for the Notes tab */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';
import { callApi } from '../utils/api';
import type { Note } from '../types';

export function NotesPanel(): JSX.Element | null {
  const [notes, setNotes] = useState<Note[]>(store.getState().notes);
  const [newNoteTitle, setNewNoteTitle] = useState('');
  const [newNoteContent, setNewNoteContent] = useState('');
  const [currentTab, setCurrentTab] = useState(store.getState().currentTab);
  const [authToken, setAuthToken] = useState(store.getState().authToken);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setNotes(state.notes);
      setCurrentTab(state.currentTab);
      setAuthToken(state.authToken);
    });
    return unsubscribe;
  }, []);

  if (currentTab !== 'notes') return null;

  const handleAddNote = async () => {
    const title = newNoteTitle.trim() || 'Untitled';
    const content = newNoteContent.trim();
    if (!content) return;

    const result = await callApi(
      () => authToken
        ? window.pywebview.api.add_note_db(authToken, title, content)
        : window.pywebview.api.add_note(content),
      { ok: false }
    );

    if (result.ok && result.note) {
      // Convert legacy note format if needed
      const rawNote = result.note as any;
      const note: Note = 'title' in rawNote ? rawNote : {
        id: rawNote.id,
        title: 'Untitled',
        content: rawNote.text,
        created_at: rawNote.created_at,
        updated_at: rawNote.created_at
      };
      store.setState({ notes: [note, ...notes] });
      setNewNoteTitle('');
      setNewNoteContent('');
    }
  };

  const handleDeleteNote = async (noteId: number) => {
    const result = await callApi(
      () => authToken
        ? window.pywebview.api.delete_note_db(authToken, noteId)
        : window.pywebview.api.delete_note(noteId),
      { ok: false }
    );

    if (result.ok) {
      store.setState({ notes: notes.filter(n => n.id !== noteId) });
    }
  };

  return (
    <div id="notes-tab" className="tab-panel active">
      <p id="notes-hint" style={{ color: 'var(--muted)', fontSize: '12px', marginBottom: '12px' }}>
        {authToken
          ? 'Personal notes — saved to your account database'
          : 'Personal notes — saved locally in notes.json'}
      </p>
      <div id="note-input-row" style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
        <input
          id="note-title-input"
          type="text"
          value={newNoteTitle}
          onChange={e => setNewNoteTitle(e.target.value)}
          placeholder="Title (optional)"
          style={{
            padding: '10px 12px',
            background: 'var(--panel)',
            border: '1px solid var(--border)',
            borderRadius: '4px',
            color: 'var(--text)',
            fontSize: '13px',
            fontFamily: 'var(--font-mono)'
          }}
        />
        <textarea
          id="note-input"
          value={newNoteContent}
          onChange={e => setNewNoteContent(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && !e.shiftKey && (e.preventDefault(), handleAddNote())}
          placeholder="Write a note... (Enter to save, Shift+Enter for new line)"
          rows={3}
          style={{
            padding: '10px 12px',
            background: 'var(--panel)',
            border: '1px solid var(--border)',
            borderRadius: '4px',
            color: 'var(--text)',
            fontSize: '13px',
            fontFamily: 'var(--font-mono)',
            resize: 'vertical',
            minHeight: '80px'
          }}
        />
        <button id="note-add-btn" onClick={handleAddNote} disabled={!newNoteContent.trim()} style={{
          padding: '10px 16px',
          background: 'var(--accent)',
          border: 'none',
          borderRadius: '4px',
          color: '#0b1220',
          fontSize: '13px',
          fontWeight: 'bold',
          fontFamily: 'var(--font-mono)',
          cursor: newNoteContent.trim() ? 'pointer' : 'not-allowed',
          opacity: newNoteContent.trim() ? 1 : 0.5
        }}>
          Add Note
        </button>
      </div>
      <ul id="notes-list" style={{ listStyle: 'none', padding: 0, marginTop: '16px' }}>
        {notes.length === 0 ? (
          <li className="notes-empty" style={{ color: 'var(--muted)', textAlign: 'center', padding: '20px' }}>
            No notes yet. Add one above!
          </li>
        ) : (
          notes.map(note => (
            <li key={note.id} className="note-item" style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'flex-start',
              padding: '12px',
              background: 'var(--panel)',
              border: '1px solid var(--border)',
              borderRadius: '4px',
              marginBottom: '8px'
            }}>
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 'bold', fontSize: '13px', marginBottom: '4px', color: 'var(--text)' }}>
                  {note.title}
                </div>
                <div style={{ fontSize: '13px', color: 'var(--muted)', fontFamily: 'var(--font-mono)', whiteSpace: 'pre-wrap' }}>
                  {note.content}
                </div>
                <div style={{ fontSize: '11px', color: 'var(--muted)', marginTop: '4px' }}>
                  {new Date(note.updated_at).toLocaleString()}
                </div>
              </div>
              <button
                className="note-delete"
                onClick={() => handleDeleteNote(note.id)}
                title="Delete note"
                style={{
                  background: 'none',
                  border: 'none',
                  color: 'var(--muted)',
                  cursor: 'pointer',
                  fontSize: '16px',
                  lineHeight: 1,
                  padding: '4px 8px'
                }}
              >
                ✕
              </button>
            </li>
          ))
        )}
      </ul>
    </div>
  );
}