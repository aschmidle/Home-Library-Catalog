from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from .. import auth as auth_lib
from ..config import settings
from ..deps import get_current_patron, get_db
from ..models import Patron
from ..schemas import LoginRequest, MeResponse


router = APIRouter()


@router.post("/login", response_model=MeResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> MeResponse:
    pid = payload.patron_id.strip().upper() if payload.patron_id.upper() == "ADMIN" else payload.patron_id.strip()
    patron = db.get(Patron, pid)
    now = datetime.utcnow()
    if patron and patron.locked_until and patron.locked_until > now:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "account locked, try later")

    if not patron or not auth_lib.verify_pin(payload.pin, patron.pin_hash):
        if patron:
            patron.failed_attempts += 1
            if patron.failed_attempts >= settings.failed_attempt_limit:
                patron.locked_until = now + timedelta(minutes=settings.lockout_minutes)
                patron.failed_attempts = 0
            db.add(patron)
            db.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid credentials")

    patron.failed_attempts = 0
    patron.locked_until = None
    db.add(patron)
    db.commit()

    request.session["patron_id"] = patron.id
    return MeResponse(id=patron.id, name=patron.name, role=patron.role)


@router.post("/logout")
def logout(request: Request) -> dict:
    request.session.clear()
    return {"ok": True}


@router.get("/me", response_model=MeResponse)
def me(patron: Patron = Depends(get_current_patron)) -> MeResponse:
    return MeResponse(id=patron.id, name=patron.name, role=patron.role)
