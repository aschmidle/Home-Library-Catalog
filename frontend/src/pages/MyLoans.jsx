import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api/client.js';

function fmt(d) {
  return new Date(d).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' });
}

export default function MyLoans() {
  const [loans, setLoans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');

  useEffect(() => {
    api.get('/loans/me')
      .then(setLoans)
      .catch((e) => setErr(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Loading…</div>;
  if (err) return <div className="error">{err}</div>;
  if (loans.length === 0) return <div className="empty">You have no books checked out.</div>;

  return (
    <>
      {loans.map((l) => (
        <Link key={l.id} to={`/books/${l.book_id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
          <div className="card loan-row">
            <div>
              <div style={{ fontWeight: 600 }}>{l.book_title}</div>
              <div className="due">Due {fmt(l.due_at)}</div>
            </div>
            {l.overdue && <span className="badge overdue">overdue</span>}
          </div>
        </Link>
      ))}
    </>
  );
}
