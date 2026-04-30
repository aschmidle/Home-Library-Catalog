from app.call_number import assign_call_number


def test_fiction_basic():
    assert assign_call_number("fiction", ["F. Scott Fitzgerald"]) == "FIC FIT"


def test_fiction_single_name_padded():
    # "Madonna" -> "MAD"
    assert assign_call_number("fiction", ["Madonna"]) == "FIC MAD"


def test_fiction_short_last_name_padded():
    # "bell hooks" -> last token "hooks" -> "HOO"
    assert assign_call_number("fiction", ["bell hooks"]) == "FIC HOO"


def test_fiction_two_letter_last_name_padded_with_X():
    assert assign_call_number("fiction", ["Yo Yo Ma"]) == "FIC MAX"


def test_nonfiction_with_dewey():
    assert assign_call_number("nonfiction", ["Eric Matthes"], "005.133") == "005.133 MAT"


def test_nonfiction_missing_dewey_falls_back_to_unc():
    assert assign_call_number("nonfiction", ["Eric Matthes"]) == "UNC MAT"


def test_unknown_genre():
    assert assign_call_number("unknown", ["Some Author"]) == "UNC AUT"


def test_no_authors():
    assert assign_call_number("fiction", []) == "FIC UNK"
    assert assign_call_number("fiction", None) == "FIC UNK"


def test_punctuation_in_name_stripped():
    # "Dr. Seuss" -> last token "Seuss" -> "SEU"
    assert assign_call_number("fiction", ["Dr. Seuss"]) == "FIC SEU"


def test_call_number_uppercase():
    assert assign_call_number("fiction", ["jane smith"]) == "FIC SMI"
