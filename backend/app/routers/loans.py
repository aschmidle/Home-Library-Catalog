from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from ..config import settings
from ..deps import get_current_patron, get_db, require_admin
from ..models import Book, Loan, Patron
from ..schemas import LoanOut


router = APIRouter()


def _loan_to_out(loan: Loan, now: datetime | None = None) -> LoanOut:
    now = now or datetime.utcnow()
    return LoanOut(
        id=loan.id,
        book_id=loan.book_id,
        book_title=loan.book.title,
        book_call_number=loan.book.call_number,
        patron_id=loan.patron_id,
        patron_name=loan.patron.name,
        checked_out_at=loan.checked_out_at,
        due_at=loan.due_at,
        returned_at=loan.returned_at,
        overdue=loan.returned_at is None and loan.due_at < now,
    )


@router.post("/checkout/{book_id}", response_model=LoanOut, status_code=status.HTTP_201_CREATED)
def checkout(
    book_id: int,
    db: Session = Depends(get_db),
    patron: Patron = Depends(get_current_patron),
) -> LoanOut:
    if patron.role == "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "admin cannot check out books; use a patron account")

    # SQLite: BEGIN IMMEDIATE makes the transaction reserve a write lock so the
    # availability re-check inside the txn is race-safe.
    bind = db.get_bind()
    if bind.dialect.name == "sqlite":
        db.execute(text("BEGIN IMMEDIATE"))

    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "book not found")

    active = db.execute(
        select(Loan).where(Loan.book_id == book_id, Loan.returned_at.is_(None))
    ).scalar_one_or_none()
    if active:
        raise HTTPException(status.HTTP_409_CONFLICT, "book is already checked out")

    now = datetime.utcnow()
    loan = Loan(
        book_id=book_id,
        patron_id=patron.id,
        checked_out_at=now,
        due_at=now + timedelta(days=settings.loan_period_days),
    )
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return _loan_to_out(loan)


@router.post("/return/{book_id}", response_model=LoanOut)
def return_book(
    book_id: int,
    db: Session = Depends(get_db),
    patron: Patron = Depends(get_current_patron),
) -> LoanOut:
    loan = db.execute(
        select(Loan).where(Loan.book_id == book_id, Loan.returned_at.is_(None))
    ).scalar_one_or_none()
    if not loan:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "no active loan for that book")
    if patron.role != "admin" and loan.patron_id != patron.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "not your loan")
    loan.returned_at = datetime.utcnow()
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return _loan_to_out(loan)


@router.get("/me", response_model=list[LoanOut])
def my_loans(
    db: Session = Depends(get_db),
    patron: Patron = Depends(get_current_patron),
) -> list[LoanOut]:
    rows = db.execute(
        select(Loan)
        .where(Loan.patron_id == patron.id, Loan.returned_at.is_(None))
        .order_by(Loan.due_at)
    ).scalars().all()
    return [_loan_to_out(l) for l in rows]


@router.get("", response_model=list[LoanOut])
def all_active_loans(
    db: Session = Depends(get_db),
    _admin: Patron = Depends(require_admin),
) -> list[LoanOut]:
    rows = db.execute(
        select(Loan).where(Loan.returned_at.is_(None)).order_by(Loan.due_at)
    ).scalars().all()
    return [_loan_to_out(l) for l in rows]
