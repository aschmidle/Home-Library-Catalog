from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


# ---------- auth ----------

class LoginRequest(BaseModel):
    patron_id: str
    pin: str


class MeResponse(BaseModel):
    id: str
    name: str
    role: Literal["admin", "patron"]


# ---------- patrons ----------

class PatronCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    pin: str = Field(min_length=4, max_length=12)


class PatronOut(BaseModel):
    id: str
    name: str
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PatronCreateOut(PatronOut):
    pass


# ---------- books ----------

class BookCreate(BaseModel):
    isbn: str | None = None
    title: str | None = None
    authors: list[str] | None = None
    genre: Literal["fiction", "nonfiction", "unknown"] | None = None
    dewey_class: str | None = None
    call_number_override: str | None = None


class BookOut(BaseModel):
    id: int
    isbn: str | None
    title: str
    authors: list[str]
    genre: str
    dewey_class: str | None
    call_number: str
    available: bool
    raw_metadata: dict[str, Any]
    created_at: datetime


class IsbnLookupOut(BaseModel):
    found: bool
    partial: bool
    isbn: str
    title: str | None = None
    authors: list[str] = []
    genre: Literal["fiction", "nonfiction", "unknown"] = "unknown"
    dewey_class: str | None = None
    raw: dict[str, Any] = {}
    missing: list[str] = []


# ---------- loans ----------

class LoanOut(BaseModel):
    id: int
    book_id: int
    book_title: str
    book_call_number: str
    patron_id: str
    patron_name: str
    checked_out_at: datetime
    due_at: datetime
    returned_at: datetime | None
    overdue: bool
