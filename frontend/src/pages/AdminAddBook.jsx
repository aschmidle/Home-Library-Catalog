import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api/client.js';

export default function AdminAddBook() {
  const navigate = useNavigate();
  const [step, setStep] = useState('isbn'); // 'isbn' | 'confirm'
  const [isbn, setIsbn] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [draft, setDraft] = useState({
    title: '', authorsCsv: '', genre: 'unknown', dewey_class: '', call_number_override: '',
  });
  const [partialNote, setPartialNote] = useState('');

  async function lookup(e) {
    e.preventDefault();
    setBusy(true); setErr(''); setPartialNote('');
    try {
      const data = await api.get(`/books/lookup/${encodeURIComponent(isbn.trim())}`);
      setDraft({
        title: data.title || '',
        authorsCsv: (data.authors || []).join(', '),
        genre: data.genre || 'unknown',
        dewey_class: data.dewey_class || '',
        call_number_override: '',
      });
      if (!data.found) setPartialNote('Open Library returned no record. Enter the metadata manually.');
      else if (data.partial) setPartialNote(`Open Library record was incomplete. Missing: ${data.missing.join(', ')}.`);
      setStep('confirm');
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function save(e) {
    e.preventDefault();
    setBusy(true); setErr('');
    try {
      const authors = draft.authorsCsv.split(',').map((s) => s.trim()).filter(Boolean);
      const created = await api.post('/books', {
        isbn: isbn.trim() || null,
        title: draft.title.trim() || null,
        authors,
        genre: draft.genre,
        dewey_class: draft.dewey_class.trim() || null,
        call_number_override: draft.call_number_override.trim() || null,
      });
      navigate(`/books/${created.id}`);
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  function skipLookup() {
    setIsbn('');
    setDraft({ title: '', authorsCsv: '', genre: 'unknown', dewey_class: '', call_number_override: '' });
    setPartialNote('');
    setStep('confirm');
  }

  if (step === 'isbn') {
    return (
      <div className="card">
        <h2 style={{ marginTop: 0 }}>Add a book</h2>
        <form onSubmit={lookup}>
          <label>
            <span>ISBN</span>
            <input
              value={isbn}
              onChange={(e) => setIsbn(e.target.value)}
              placeholder="9781593279288"
              inputMode="numeric"
              required
            />
          </label>
          {err && <div className="error">{err}</div>}
          <button className="primary" type="submit" disabled={busy}>
            {busy ? 'Looking up…' : 'Look up on Open Library'}
          </button>
          <div style={{ marginTop: 12 }}>
            <button type="button" className="secondary" onClick={skipLookup}>
              Or enter manually (no ISBN)
            </button>
          </div>
        </form>
      </div>
    );
  }

  return (
    <div className="card">
      <h2 style={{ marginTop: 0 }}>Confirm book details</h2>
      {partialNote && <div className="notice">{partialNote}</div>}
      <form onSubmit={save}>
        <label>
          <span>Title *</span>
          <input value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} required />
        </label>
        <label>
          <span>Author(s), comma-separated *</span>
          <input
            value={draft.authorsCsv}
            onChange={(e) => setDraft({ ...draft, authorsCsv: e.target.value })}
            required
          />
        </label>
        <label>
          <span>Genre</span>
          <select value={draft.genre} onChange={(e) => setDraft({ ...draft, genre: e.target.value })}>
            <option value="fiction">Fiction</option>
            <option value="nonfiction">Nonfiction</option>
            <option value="unknown">Unknown</option>
          </select>
        </label>
        <label>
          <span>Dewey class (nonfiction; leave blank if unsure)</span>
          <input
            value={draft.dewey_class}
            onChange={(e) => setDraft({ ...draft, dewey_class: e.target.value })}
            placeholder="e.g. 005.133"
          />
        </label>
        <label>
          <span>Call-number override (optional)</span>
          <input
            value={draft.call_number_override}
            onChange={(e) => setDraft({ ...draft, call_number_override: e.target.value })}
            placeholder="leave blank to auto-assign"
          />
        </label>
        {err && <div className="error">{err}</div>}
        <button className="primary" type="submit" disabled={busy}>
          {busy ? 'Saving…' : 'Save book'}
        </button>
        <div style={{ marginTop: 12 }}>
          <button type="button" className="secondary" onClick={() => setStep('isbn')}>Back</button>
        </div>
      </form>
    </div>
  );
}
