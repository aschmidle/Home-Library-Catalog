import { useEffect, useState } from 'react';
import { api } from '../api/client.js';
import BookCard from '../components/BookCard.jsx';

export default function Browse() {
  const [books, setBooks] = useState([]);
  const [q, setQ] = useState('');
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');

  useEffect(() => { reload(''); }, []);

  async function reload(query) {
    setLoading(true);
    setErr('');
    try {
      const data = await api.get(`/books${query ? `?q=${encodeURIComponent(query)}` : ''}`);
      setBooks(data);
    } catch (e) {
      setErr(e.message || 'Could not load catalog');
    } finally {
      setLoading(false);
    }
  }

  function onSearch(e) {
    e.preventDefault();
    reload(q);
  }

  return (
    <>
      <form className="search-row" onSubmit={onSearch}>
        <input
          placeholder="Search title, author, call number…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <button className="secondary" type="submit">Search</button>
      </form>
      {loading && <div className="loading">Loading…</div>}
      {err && <div className="error">{err}</div>}
      {!loading && !err && books.length === 0 && (
        <div className="empty">No books match. Try a different search.</div>
      )}
      {books.map((b) => <BookCard key={b.id} book={b} />)}
    </>
  );
}
