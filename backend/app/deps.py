from typing import Generator

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from .db import SessionLocal
from .models import Patron


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_patron(request: Request, db: Session = Depends(get_db)) -> Patron:
    pid = request.session.get("patron_id")
    if not pid:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "not authenticated")
    patron = db.get(Patron, pid)
    if not patron:
        request.session.clear()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "session invalid")
    return patron


def require_admin(patron: Patron = Depends(get_current_patron)) -> Patron:
    if patron.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "admin only")
    return patron
