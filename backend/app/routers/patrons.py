from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import auth as auth_lib
from ..deps import get_db, require_admin
from ..models import Patron
from ..schemas import PatronCreate, PatronCreateOut, PatronOut


router = APIRouter()


def _next_patron_id(db: Session) -> str:
    """P0001, P0002, ... — admin row uses 'ADMIN' so it's skipped here."""
    rows = db.execute(
        select(Patron.id).where(Patron.id.like("P%"))
    ).scalars().all()
    nums = []
    for pid in rows:
        try:
            nums.append(int(pid[1:]))
        except ValueError:
            continue
    n = (max(nums) + 1) if nums else 1
    return f"P{n:04d}"


@router.get("", response_model=list[PatronOut])
def list_patrons(db: Session = Depends(get_db), _admin: Patron = Depends(require_admin)) -> list[PatronOut]:
    rows = db.execute(select(Patron).order_by(Patron.created_at)).scalars().all()
    return [PatronOut.model_validate(p) for p in rows]


@router.post("", response_model=PatronCreateOut, status_code=status.HTTP_201_CREATED)
def create_patron(
    payload: PatronCreate,
    db: Session = Depends(get_db),
    _admin: Patron = Depends(require_admin),
) -> PatronCreateOut:
    pid = _next_patron_id(db)
    if db.get(Patron, pid):
        raise HTTPException(status.HTTP_409_CONFLICT, "patron id collision, retry")
    patron = Patron(
        id=pid,
        name=payload.name.strip(),
        pin_hash=auth_lib.hash_pin(payload.pin),
        role="patron",
    )
    db.add(patron)
    db.commit()
    db.refresh(patron)
    return PatronCreateOut.model_validate(patron)
