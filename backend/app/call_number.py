"""Pure call-number assignment.

Rules:
  fiction                       -> "FIC " + first 3 letters of last word in author
  nonfiction with dewey_class   -> "<dewey> " + first 3 letters of last word in author
  otherwise                     -> "UNC " + first 3 letters of last word in author
"""
from __future__ import annotations


def _author_prefix(authors: list[str] | None) -> str:
    name = (authors[0] if authors else "") or ""
    last = name.strip().split()[-1] if name.strip() else "UNK"
    letters = "".join(c for c in last if c.isalpha()).upper()
    if not letters:
        letters = "UNK"
    return letters[:3].ljust(3, "X")


def assign_call_number(
    genre: str,
    authors: list[str] | None,
    dewey_class: str | None = None,
) -> str:
    prefix = _author_prefix(authors)
    g = (genre or "").lower()
    if g == "fiction":
        return f"FIC {prefix}"
    if g == "nonfiction" and dewey_class:
        return f"{dewey_class.strip()} {prefix}"
    return f"UNC {prefix}"
