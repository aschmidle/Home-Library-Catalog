import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext.jsx';

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate('/login');
  }

  return (
    <div className="app">
      <header className="topbar">
        <h1><Link to="/" style={{ color: 'white', textDecoration: 'none' }}>Home Library</Link></h1>
        <nav>
          {user && <NavLink to="/">Browse</NavLink>}
          {user && user.role === 'patron' && <NavLink to="/loans">My Loans</NavLink>}
          {user && user.role === 'admin' && <NavLink to="/admin/add">Add</NavLink>}
          {user && user.role === 'admin' && <NavLink to="/admin/loans">Loans</NavLink>}
          {user && user.role === 'admin' && <NavLink to="/admin/patrons">Patrons</NavLink>}
          {user && <button onClick={handleLogout} title={`${user.id} (${user.role})`}>Sign out</button>}
        </nav>
      </header>
      <main>{children}</main>
    </div>
  );
}
