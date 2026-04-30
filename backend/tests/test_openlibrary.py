import httpx
import respx

from app.openlibrary import lookup_isbn


@respx.mock
def test_isbn_endpoint_happy_path():
    isbn = "9781593279288"
    respx.get(f"https://openlibrary.org/isbn/{isbn}.json").mock(
        return_value=httpx.Response(
            200,
            json={
                "title": "Python Crash Course",
                "authors": [{"key": "/authors/OL1A"}],
                "dewey_decimal_class": ["005.133"],
                "works": [{"key": "/works/OL1W"}],
            },
        )
    )
    respx.get("https://openlibrary.org/authors/OL1A.json").mock(
        return_value=httpx.Response(200, json={"name": "Eric Matthes"})
    )
    respx.get("https://openlibrary.org/works/OL1W.json").mock(
        return_value=httpx.Response(200, json={"subjects": ["Python (Computer program language)"]})
    )

    out = lookup_isbn(isbn)
    assert out["found"] is True
    assert out["title"] == "Python Crash Course"
    assert out["authors"] == ["Eric Matthes"]
    assert out["dewey_class"] == "005.133"
    assert out["genre"] == "unknown"  # subjects don't trigger fiction/nonfiction hints
    assert out["partial"] is False


@respx.mock
def test_isbn_404_falls_back_to_books_endpoint():
    isbn = "9780743273565"
    respx.get(f"https://openlibrary.org/isbn/{isbn}.json").mock(
        return_value=httpx.Response(404)
    )
    respx.get("https://openlibrary.org/api/books").mock(
        return_value=httpx.Response(
            200,
            json={
                f"ISBN:{isbn}": {
                    "title": "The Great Gatsby",
                    "authors": [{"name": "F. Scott Fitzgerald"}],
                    "subjects": [{"name": "Fiction, classics"}],
                }
            },
        )
    )

    out = lookup_isbn(isbn)
    assert out["found"] is True
    assert out["title"] == "The Great Gatsby"
    assert out["authors"] == ["F. Scott Fitzgerald"]
    assert out["genre"] == "fiction"
    assert out["dewey_class"] is None
    assert "dewey_class" in out["missing"]


@respx.mock
def test_both_endpoints_fail_returns_empty():
    isbn = "9999999999999"
    respx.get(f"https://openlibrary.org/isbn/{isbn}.json").mock(return_value=httpx.Response(404))
    respx.get("https://openlibrary.org/api/books").mock(return_value=httpx.Response(200, json={}))

    out = lookup_isbn(isbn)
    assert out["found"] is False
    assert out["title"] is None
    assert out["authors"] == []


@respx.mock
def test_dashes_in_isbn_stripped():
    isbn_input = "978-1-59327-928-8"
    isbn_clean = "9781593279288"
    respx.get(f"https://openlibrary.org/isbn/{isbn_clean}.json").mock(
        return_value=httpx.Response(200, json={"title": "x", "authors": []})
    )
    out = lookup_isbn(isbn_input)
    assert out["isbn"] == isbn_clean
    assert out["title"] == "x"
