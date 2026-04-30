import { useEffect, useState } from 'react';
import { api } from '../api/client.js';

export default function AdminPatrons() {
  const [patrons, setPatrons] = useState([]);
  const [name, setName] = useState('');
  const [pin, setPin] = useState('');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const [created, setCreated] = useState(null);

  useEffect(() => { reload(); }, []);

  async function reload() {
    try { setPatrons(await api.get('/patrons')); }
    catch (e) { setErr(e.message); }
  }

  async function submit(e) {
    e.preventDefault();
    setErr(''); setBusy(true); setCreated(null);
    try {
      const p = await api.post('/patrons', { name: name.trim(), pin });
      setCreated({ ...p, pin });
      setName(''); setPin('');
      await reload();
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <div className="card">
        <h2 style={{ marginTop: 0 }}>New patron</h2>
        <form onSubmit={submit}>
          <label>
            <span>Name</span>
            <input value={name} onChange={(e) => setName(e.target.value)} required />
          </label>
          <label>
            <span>PIN (4–12 digits)</span>
            <input
              type="text"
              value={pin}
              onChange={(e) => setPin(e.target.value)}
              minLength={4}
              maxLength={12}
              inputMode="numeric"
              required
            />
          </label>
          {err && <div className="error">{err}</div>}
          <button className="primary" type="submit" disabled={busy}>
            {busy ? 'Creating…' : 'Create patron'}
          </button>
        </form>
        {created && (
          <div className="notice" style={{ marginTop: 12 }}>
            Created <strong>{created.id}</strong> — give them this ID and the PIN you set ({created.pin}).
          </div>
        )}
      </div>

      <h3 style={{ margin: '20px 0 8px' }}>All patrons</h3>
      {patrons.map((p) => (
        <div key={p.id} className="card" style={{ display: 'flex', justifyContent: 'space-between' }}>
          <div>
            <div style={{ fontWeight: 600 }}>{p.name}</div>
            <div className="due">{p.id} · {p.role}</div>
          </div>
        </div>
      ))}
    </>
  );
}
