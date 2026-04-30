"""Open Library ISBN lookup with fallback chain.

Best-effort. Always returns a result (possibly partial) so the admin form can prefill.
"""
from __future__ import annotations

from typing import Any

import httpx

OL_BASE = "https://openlibrary.org"
TIMEOUT = httpx.Timeout(5.0)


_FICTION_HINTS = ("fiction", "novel", "stories", "short story")
_NONFICTION_HINTS = ("non-fiction", "nonfiction")


def _classify(subjects: list[str]) -> str:
    text = " | ".join(s.lower() for s in subjects)
    if any(h in text for h in _NONFICTION_HINTS):
        return "nonfiction"
    if any(h in text for h in _FICTION_HINTS):
        return "fiction"
    return "unknown"


def _empty_result(isbn: str) -> dict[str, Any]:
    return {
        "found": False,
        "partial": False,
        "isbn": isbn,
        "title": None,
        "authors": [],
        "genre": "unknown",
        "dewey_class": None,
        "raw": {},
        "missing": ["title", "authors", "dewey_class"],
    }


def _resolve_authors(client: httpx.Client, author_refs: list[dict]) -> list[str]:
    names: list[str] = []
    for ref in author_refs or []:
        key = ref.get("key") if isinstance(ref, dict) else None
        if not key:
            continue
        try:
            r = client.get(f"{OL_BASE}{key}.json", timeout=TIMEOUT)
            if r.status_code == 200:
                data = r.json()
                name = data.get("name")
                if name:
                    names.append(name)
        except httpx.HTTPError:
            continue
    return names


def _from_isbn_endpoint(client: httpx.Client, isbn: str) -> dict[str, Any] | None:
    r = client.get(f"{OL_BASE}/isbn/{isbn}.json", timeout=TIMEOUT)
    if r.status_code != 200:
        return None
    edition = r.json()
    title = edition.get("title")
    authors = _resolve_authors(client, edition.get("authors") or [])
    dewey = None
    dewey_list = edition.get("dewey_decimal_class") or []
    if dewey_list:
        dewey = dewey_list[0]

    subjects: list[str] = []
    works = edition.get("works") or []
    if works:
        wkey = works[0].get("key")
        if wkey:
            try:
                wr = client.get(f"{OL_BASE}{wkey}.json", timeout=TIMEOUT)
                if wr.status_code == 200:
                    work = wr.json()
                    subjects = work.get("subjects") or []
                    if not dewey:
                        dl = work.get("dewey_decimal_class") or []
                        if dl:
                            dewey = dl[0]
            except httpx.HTTPError:
                pass

    return {
        "title": title,
        "authors": authors,
        "dewey_class": dewey,
        "genre": _classify(subjects),
        "raw": {"edition": edition, "subjects": subjects},
    }


def _from_books_endpoint(client: httpx.Client, isbn: str) -> dict[str, Any] | None:
    r = client.get(
        f"{OL_BASE}/api/books",
        params={"bibkeys": f"ISBN:{isbn}", "format": "json", "jscmd": "data"},
        timeout=TIMEOUT,
    )
    if r.status_code != 200:
        return None
    data = r.json() or {}
    record = data.get(f"ISBN:{isbn}")
    if not record:
        return None
    title = record.get("title")
    authors = [a.get("name") for a in (record.get("authors") or []) if a.get("name")]
    subjects = [s.get("name", "") for s in (record.get("subjects") or [])]
    classifications = record.get("classifications") or {}
    dewey = None
    if classifications.get("dewey_decimal_class"):
        dewey = classifications["dewey_decimal_class"][0]
    return {
        "title": title,
        "authors": authors,
        "dewey_class": dewey,
        "genre": _classify(subjects),
        "raw": {"books_data": record},
    }


def lookup_isbn(isbn: str) -> dict[str, Any]:
    """Return a dict matching IsbnLookupOut. Never raises on network errors."""
    isbn = isbn.replace("-", "").replace(" ", "")
    result = _empty_result(isbn)
    try:
        with httpx.Client(headers={"User-Agent": "HomeLibraryCatalog/1.0"}) as client:
            data = None
            try:
                data = _from_isbn_endpoint(client, isbn)
            except httpx.HTTPError:
                data = None
            if not data:
                try:
                    data = _from_books_endpoint(client, isbn)
                except httpx.HTTPError:
                    data = None
            if not data:
                return result
            missing = []
            if not data.get("title"):
                missing.append("title")
            if not data.get("authors"):
                missing.append("authors")
            if not data.get("dewey_class"):
                missing.append("dewey_class")
            return {
                "found": True,
                "partial": bool(missing),
                "isbn": isbn,
                "title": data.get("title"),
                "authors": data.get("authors") or [],
                "genre": data.get("genre") or "unknown",
                "dewey_class": data.get("dewey_class"),
                "raw": data.get("raw") or {},
                "missing": missing,
            }
    except Exception:
        return result
