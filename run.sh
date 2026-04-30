#!/usr/bin/env bash
# Build the PWA, copy it next to the backend, and start the API server.
# Usage:
#   ./run.sh                # default port 8000
#   PORT=8080 ./run.sh
#   HOST=0.0.0.0 ./run.sh   # expose on the LAN
set -euo pipefail

cd "$(dirname "$0")"

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"

# 1. Build the frontend
echo "==> building frontend"
( cd frontend && npm install --silent && npm run build --silent )

# 2. Copy the build into the backend's static dir
echo "==> staging static assets into backend/static"
rm -rf backend/static
mkdir -p backend/static
cp -R frontend/dist/. backend/static/

# 3. Seed (idempotent — only creates the ADMIN row if missing)
echo "==> seeding database (admin only)"
( cd backend && python3 -m app.seed )

# 4. Start uvicorn (single worker — SQLite-friendly)
echo "==> starting API on http://${HOST}:${PORT}"
cd backend
exec python3 -m uvicorn app.main:app --host "$HOST" --port "$PORT" --workers 1
