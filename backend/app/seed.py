"""Idempotent seed script.

Usage:
    python -m app.seed              # creates ADMIN patron only
    python -m app.seed --demo       # also adds 4 sample books via ISBN lookup

Safe to run repeatedly. Existing rows are not modified except admin PIN if
the env-var ADMIN_PIN differs from a fresh install (admin row is not rewritten
once created — re-create the DB to rotate it).
"""
from __future__ import annotations

import argparse
import sys

from sqlalchemy import select

from . import auth as auth_lib
from .call_number import assign_call_number
from .config import settings
from .db import SessionLocal, init_db
from .models import Book, Patron
from .openlibrary import lookup_isbn


DEMO_ISBNS = [
    "9781593279288",  # Python Crash Course (Eric Matthes)
    "9780760340509",  # Ultimate Speed Secrets (Ross Bentley)
    "9781118921289",  # Bogleheads' Guide to Investing
    "9780743273565",  # The Great Gatsby
]


def ensure_admin() -> None:
    with SessionLocal() as db:
        if db.get(Patron, "ADMIN"):
            print("admin: already exists")
            return
        admin = Patron(
            id="ADMIN",
            name="Administrator",
            pin_hash=auth_lib.hash_pin(settings.admin_pin),
            role="admin",
        )
        db.add(admin)
        db.commit()
        print(f"admin: created (login id=ADMIN, pin from ADMIN_PIN env)")


def seed_demo_books() -> None:
    with SessionLocal() as db:
        existing_isbns = set(
            db.execute(select(Book.isbn)).scalars().all()
        )
        for isbn in DEMO_ISBNS:
            if isbn in existing_isbns:
                print(f"book {isbn}: already present")
                continue
            print(f"book {isbn}: looking up ...")
            data = lookup_isbn(isbn)
            if not data.get("found") or not data.get("title") or not data.get("authors"):
                print(f"  -> SKIP (Open Library returned insufficient data)")
                continue
            call = assign_call_number(
                data.get("genre") or "unknown",
                data.get("authors") or [],
                data.get("dewey_class"),
            )
            book = Book(
                isbn=isbn,
                title=data["title"],
                authors_json=data["authors"],
                genre=data.get("genre") or "unknown",
                dewey_class=data.get("dewey_class"),
                call_number=call,
                raw_metadata=data.get("raw") or {},
            )
            db.add(book)
            db.commit()
            print(f"  -> added id={book.id} call={book.call_number}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Seed the library database")
    p.add_argument("--demo", action="store_true", help="also seed sample books")
    args = p.parse_args(argv)

    init_db()
    ensure_admin()
    if args.demo:
        seed_demo_books()
    return 0


if __name__ == "__main__":
    sys.exit(main())
