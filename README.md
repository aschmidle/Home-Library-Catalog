# Home Library Catalog

A self-hosted catalog for a personal/home library. Patrons can browse the collection and check out books from their phone; the administrator adds new books by ISBN (metadata is pulled from Open Library), and the system auto-assigns call numbers. Designed to run on the local network as a Progressive Web App that installs to the home screen.

## Features

- **Browse and search** the catalog by title, author, call number, or ISBN.
- **Check out books** with a personal patron ID and 4–12 digit PIN. Loans are 30 days.
- **Each book has a unique numeric ID** (the database row id), used as the checkout reference.
- **Add books by ISBN** — metadata is fetched from the Open Library API (no credentials required).
- **Automatic call numbers**:
  - Fiction → `FIC XXX` where `XXX` is the first three letters of the author's last name (uppercase).
  - Nonfiction → `<Dewey class> XXX` (e.g. `005.133 MAT`).
  - Unknown / Dewey missing → `UNC XXX` placeholder; admin can override.
- **Roles**: a single `ADMIN` account plus any number of patrons. Admins add books and create patrons; patrons browse and check out.
- **Mobile**: installable PWA — works on iOS Safari, Android Chrome, and any modern desktop browser.

## Architecture

- **Backend**: FastAPI + SQLAlchemy + SQLite, signed-cookie sessions, bcrypt PIN hashing.
- **Frontend**: Vite + React + `vite-plugin-pwa`. Built artifacts are served by the same FastAPI process — single port, no CORS.
- **Metadata**: Open Library `/isbn/{isbn}.json` with fallback to `/api/books?bibkeys=ISBN:...`. Full JSON response is stored on each book as the MARC equivalent.

```
.
├── backend/    FastAPI app, models, routers, tests
├── frontend/   Vite + React PWA
├── legacy/     Archived original tkinter prototype
└── run.sh      Build PWA, seed admin, start uvicorn
```

## Setup

### Prerequisites
- Python 3.11+
- Node 18+ / npm

### One-time install
```bash
# Backend
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env — at minimum set SECRET_KEY (long random string) and ADMIN_PIN.
cd ..

# Frontend
cd frontend
npm install
cd ..
```

### Environment variables (`backend/.env`)
| Var | Purpose |
|---|---|
| `SECRET_KEY` | Signs the session cookie. Use a long random string. |
| `ADMIN_PIN` | PIN for the seeded `ADMIN` account. Set before first run. |
| `DB_URL` | SQLAlchemy URL (default `sqlite:///./library.db`). |

## Running

```bash
./run.sh                 # serves on http://127.0.0.1:8000
HOST=0.0.0.0 ./run.sh    # expose to the LAN (recommended for phone access)
```

`run.sh` builds the PWA, copies it into `backend/static/`, runs the idempotent seed (ensures the `ADMIN` row exists), and starts uvicorn. Visit `http://<your-host>:8000` in a browser.

### Seeding demo data (optional)
```bash
cd backend && python3 -m app.seed --demo
```
Adds four sample books by ISBN. Skips any that already exist; safe to re-run.

### Adding a patron
Sign in as `ADMIN`, go to **Patrons**, fill in name + PIN, and the system auto-generates `P0001`, `P0002`, ... Hand that ID and the PIN to the patron — they sign in with both.

## Mobile install (PWA)

For the install prompt and full PWA behaviour, the app must be served over HTTPS — browsers gate `Add to Home Screen` and the service worker behind a secure origin. On a home LAN the simplest path is:

1. Install [`mkcert`](https://github.com/FiloSottile/mkcert) and run `mkcert -install` once.
2. `mkcert library.local 192.168.1.x` (your host's IP) — produces `library.local+1.pem` / `library.local+1-key.pem`.
3. Set up an mDNS name (`library.local`) on your host (Avahi on Linux, built-in on macOS).
4. Run uvicorn with the cert: edit `run.sh` to add `--ssl-certfile ... --ssl-keyfile ...`.
5. On each phone, install mkcert's root CA (one-time per device).

Then visit `https://library.local:8000` on the phone → Share → **Add to Home Screen**.

For development on `localhost` you don't need HTTPS; the service worker is intentionally disabled in dev (`vite.config.js`).

## Development

```bash
# Run backend with auto-reload
cd backend && python3 -m uvicorn app.main:app --reload

# In another terminal, run frontend dev server (proxies /api to :8000)
cd frontend && npm run dev
```

### Tests
```bash
cd backend && pytest
```
26 tests cover: call-number assignment edge cases, Open Library fallback chain (HTTP mocked with `respx`), auth + lockout, books CRUD with ISBN lookup, loans + 30-day due date + double-checkout race.

## API quick reference

All routes under `/api`. Authentication via cookie session — `POST /api/auth/login` first.

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/auth/login` | none | `{patron_id, pin}` |
| POST | `/auth/logout` | any | |
| GET  | `/auth/me` | any | |
| GET  | `/books?q=&genre=` | any | search title/author/call/ISBN |
| GET  | `/books/{id}` | any | |
| GET  | `/books/lookup/{isbn}` | admin | preview Open Library data without saving |
| POST | `/books` | admin | `{isbn, title?, authors?, genre?, dewey_class?, call_number_override?}` — looks up metadata if title/authors omitted |
| DELETE | `/books/{id}` | admin | rejected if active loan exists |
| POST | `/loans/checkout/{book_id}` | patron | sets due_at = now + 30 days |
| POST | `/loans/return/{book_id}` | patron or admin | |
| GET  | `/loans/me` | patron | active loans |
| GET  | `/loans` | admin | all active loans |
| GET  | `/patrons` | admin | |
| POST | `/patrons` | admin | `{name, pin}` — auto-generates `P####` |

## Known limitations

- Open Library coverage is uneven; expect to manually fill in title/authors for ~10% of ISBNs and Dewey for ~50% of nonfiction.
- Single SQLite database; one uvicorn worker. Fine for a home library; not for a real public library.
- No password reset flow — admin must re-create a patron to change their PIN.
- Lockout and rate-limiting are per-account, not per-IP. A determined attacker on the LAN could enumerate patron IDs. Pair with WPA3 + a strong `SECRET_KEY`.
