import { useState } from 'react';
import { useNavigate, Navigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext.jsx';

export default function Login() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [patronId, setPatronId] = useState('');
  const [pin, setPin] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');

  if (user) return <Navigate to="/" replace />;

  async function submit(e) {
    e.preventDefault();
    setErr('');
    setBusy(true);
    try {
      await login(patronId.trim(), pin);
      navigate('/');
    } catch (e) {
      setErr(e.message || 'Login failed');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="app">
      <header className="topbar"><h1>Home Library</h1></header>
      <main>
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Sign in</h2>
          <p className="notice">Patrons enter your patron ID (e.g. P0001). Admins use ID "ADMIN".</p>
          <form onSubmit={submit}>
            <label>
              <span>Patron ID</span>
              <input
                value={patronId}
                onChange={(e) => setPatronId(e.target.value)}
                autoCapitalize="characters"
                autoComplete="username"
                inputMode="text"
                required
              />
            </label>
            <label>
              <span>PIN</span>
              <input
                type="password"
                value={pin}
                onChange={(e) => setPin(e.target.value)}
                inputMode="numeric"
                autoComplete="current-password"
                required
              />
            </label>
            {err && <div className="error">{err}</div>}
            <button className="primary" type="submit" disabled={busy}>
              {busy ? 'Signing in…' : 'Sign in'}
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}
