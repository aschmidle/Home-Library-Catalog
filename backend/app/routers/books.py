from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..call_number import assign_call_number
from ..deps import get_current_patron, get_db, require_admin
from ..models import Book, Loan, Patron
from ..openlibrary import lookup_isbn
from ..schemas import BookCreate, BookOut, IsbnLookupOut


router = APIRouter()


def _is_available(db: Session, book_id: int) -> bool:
    active = db.execute(
        select(Loan.id).where(Loan.book_id == book_id, Loan.returned_at.is_(None))
    ).first()
    return active is None


def _book_to_out(db: Session, book: Book) -> BookOut:
    return BookOut(
        id=book.id,
        isbn=book.isbn,
        title=book.title,
        authors=list(book.authors_json or []),
        genre=book.genre,
        dewey_class=book.dewey_class,
        call_number=book.call_number,
        available=_is_available(db, book.id),
        raw_metadata=book.raw_metadata or {},
        created_at=book.created_at,
    )


@router.get("/lookup/{isbn}", response_model=IsbnLookupOut)
def isbn_lookup(isbn: str, _admin: Patron = Depends(require_admin)) -> IsbnLookupOut:
    return IsbnLookupOut(**lookup_isbn(isbn))


@router.get("", response_model=list[BookOut])
def list_books(
    q: str | None = Query(default=None),
    genre: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _patron: Patron = Depends(get_current_patron),
) -> list[BookOut]:
    stmt = select(Book).order_by(Book.title)
    if genre:
        stmt = stmt.where(Book.genre == genre)
    rows = db.execute(stmt).scalars().all()
    out = [_book_to_out(db, b) for b in rows]
    if q:
        ql = q.lower()
        out = [b for b in out if (
            ql in b.title.lower()
            or any(ql in a.lower() for a in b.authors)
            or ql in b.call_number.lower()
            or (b.isbn and ql in b.isbn.lower())
        )]
    return out


@router.get("/{book_id}", response_model=BookOut)
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    _patron: Patron = Depends(get_current_patron),
) -> BookOut:
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "book not found")
    return _book_to_out(db, book)


@router.post("", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def create_book(
    payload: BookCreate,
    db: Session = Depends(get_db),
    _admin: Patron = Depends(require_admin),
) -> BookOut:
    raw: dict[str, Any] = {}
    title = payload.title
    authors = payload.authors or []
    genre = payload.genre or "unknown"
    dewey = payload.dewey_class
    isbn_clean = payload.isbn.replace("-", "").replace(" ", "") if payload.isbn else None

    if isbn_clean and not (title and authors):
        looked = lookup_isbn(isbn_clean)
        raw = looked.get("raw", {})
        title = title or looked.get("title")
        authors = authors or looked.get("authors") or []
        if payload.genre is None:
            genre = looked.get("genre") or "unknown"
        if dewey is None:
            dewey = looked.get("dewey_class")

    if not title or not authors:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "title and at least one author are required (manual entry needed)",
        )

    call_number = (payload.call_number_override or "").strip() or assign_call_number(genre, authors, dewey)

    book = Book(
        isbn=isbn_clean,
        title=title,
        authors_json=authors,
        genre=genre,
        dewey_class=dewey,
        call_number=call_number,
        raw_metadata=raw,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return _book_to_out(db, book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    _admin: Patron = Depends(require_admin),
) -> None:
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "book not found")
    if not _is_available(db, book_id):
        raise HTTPException(status.HTTP_409_CONFLICT, "cannot delete a book with an active loan")
    db.delete(book)
    db.commit()
