import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api/client.js';

function fmt(d) {
  return new Date(d).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' });
}

export default function AdminLoans() {
  const [loans, setLoans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState('');

  useEffect(() => {
    api.get('/loans')
      .then(setLoans)
      .catch((e) => setErr(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Loading…</div>;
  if (err) return <div className="error">{err}</div>;
  if (loans.length === 0) return <div className="empty">No active loans.</div>;

  return (
    <>
      {loans.map((l) => (
        <div key={l.id} className="card loan-row">
          <div>
            <Link to={`/books/${l.book_id}`} style={{ fontWeight: 600, textDecoration: 'none', color: 'inherit' }}>
              {l.book_title}
            </Link>
            <div className="due">
              {l.patron_id} ({l.patron_name}) · due {fmt(l.due_at)}
            </div>
          </div>
          {l.overdue && <span className="badge overdue">overdue</span>}
        </div>
      ))}
    </>
  );
}
