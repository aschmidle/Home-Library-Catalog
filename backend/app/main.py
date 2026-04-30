from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .config import settings
from .db import init_db
from .routers import auth, books, loans, patrons


app = FastAPI(title="Home Library Catalog")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie="library_session",
    max_age=settings.session_max_age_seconds,
    same_site="lax",
    https_only=False,  # set True behind HTTPS in production
)


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict:
    return {"ok": True}


app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(books.router, prefix="/api/books", tags=["books"])
app.include_router(loans.router, prefix="/api/loans", tags=["loans"])
app.include_router(patrons.router, prefix="/api/patrons", tags=["patrons"])


# Static PWA: serve built frontend from backend/static if present.
_static_dir = Path(__file__).resolve().parent.parent / "static"
if _static_dir.exists():
    _assets = _static_dir / "assets"
    if _assets.exists():
        app.mount("/assets", StaticFiles(directory=_assets), name="assets")

    @app.get("/{full_path:path}")
    def spa(full_path: str):
        # Don't shadow API routes
        if full_path.startswith("api/"):
            return {"detail": "not found"}
        candidate = _static_dir / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(_static_dir / "index.html")
