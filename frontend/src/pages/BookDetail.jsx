import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { api } from '../api/client.js';
import { useAuth } from '../auth/AuthContext.jsx';

export default function BookDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [book, setBook] = useState(null);
  const [err, setErr] = useState('');
  const [actionErr, setActionErr] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => { reload(); /* eslint-disable-next-line */ }, [id]);

  async function reload() {
    setErr('');
    try { setBook(await api.get(`/books/${id}`)); }
    catch (e) { setErr(e.message || 'Not found'); }
  }

  async function checkout() {
    setActionErr('');
    setBusy(true);
    try {
      await api.post(`/loans/checkout/${id}`);
      await reload();
    } catch (e) {
      setActionErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function returnBook() {
    setActionErr('');
    setBusy(true);
    try {
      await api.post(`/loans/return/${id}`);
      await reload();
    } catch (e) {
      setActionErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function deleteBook() {
    if (!confirm(`Delete "${book.title}"?`)) return;
    setBusy(true);
    try {
      await api.del(`/books/${id}`);
      navigate('/');
    } catch (e) {
      setActionErr(e.message);
      setBusy(false);
    }
  }

  if (err) return <div className="error">{err}</div>;
  if (!book) return <div className="loading">Loading…</div>;

  return (
    <div className="card detail">
      <h2>{book.title}</h2>
      <div className="author">{book.authors.join(', ') || 'Unknown author'}</div>
      <span className={`badge ${book.available ? 'available' : 'checked-out'}`}>
        {book.available ? 'available' : 'checked out'}
      </span>
      <dl>
        <dt>Book ID</dt><dd>#{book.id}</dd>
        <dt>Call number</dt><dd style={{ fontFamily: 'ui-monospace, monospace' }}>{book.call_number}</dd>
        <dt>Genre</dt><dd>{book.genre}</dd>
        {book.dewey_class && (<><dt>Dewey</dt><dd>{book.dewey_class}</dd></>)}
        {book.isbn && (<><dt>ISBN</dt><dd>{book.isbn}</dd></>)}
      </dl>

      {actionErr && <div className="error">{actionErr}</div>}

      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {user.role === 'patron' && book.available && (
          <button className="primary" onClick={checkout} disabled={busy}>
            {busy ? 'Checking out…' : 'Check out (1 month)'}
          </button>
        )}
        {!book.available && (
          <button className="primary" onClick={returnBook} disabled={busy}>
            {busy ? 'Returning…' : 'Return book'}
          </button>
        )}
        {user.role === 'admin' && book.available && (
          <button className="danger" onClick={deleteBook} disabled={busy}>Delete book</button>
        )}
      </div>
    </div>
  );
}
