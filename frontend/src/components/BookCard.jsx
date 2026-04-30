import { Link } from 'react-router-dom';

export default function BookCard({ book }) {
  return (
    <Link to={`/books/${book.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
      <div className="card book-card">
        <div className="title">{book.title}</div>
        <div className="author">{book.authors.join(', ') || 'Unknown author'}</div>
        <div className="meta">
          <span className="call">{book.call_number}</span>
          <span>#{book.id}</span>
          <span>{book.genre}</span>
          <span className={`badge ${book.available ? 'available' : 'checked-out'}`}>
            {book.available ? 'available' : 'checked out'}
          </span>
        </div>
      </div>
    </Link>
  );
}
