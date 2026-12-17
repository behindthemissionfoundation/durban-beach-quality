import pytest
from pydantic import ValidationError

from swimrisk.beaches import Register, UnknownBeachError, register


def test_project_register_loads_with_all_city_beaches():
    r = register()
    assert len(r.beach) == 44
    assert sum(b.cwqm for b in r.beach) == 6


@pytest.mark.parametrize(
    ("name", "beach_id"),
    [
        ("Winkelspruit", "winklespruit-beach"),  # lesson L4: old spelling
        ("TOTI MAIN", "amanzimtoti-main"),  # lesson L11: sheet names
        ("ANSTEY\u2019S BEACH", "ansteys"),  # lesson L11: curly apostrophe
        ("  umhlanga   rocks main ", "umhlanga-rocks-main"),
    ],
)
def test_resolve_any_known_spelling(name, beach_id):
    assert register().resolve(name) == beach_id


def test_unknown_names_are_errors_not_guesses():
    with pytest.raises(UnknownBeachError):
        register().resolve("Umhlanga")


def test_warner_baggies_is_a_duplicate():  # lesson L3
    assert register().is_duplicate("Warner-Baggies")
    assert not register().is_duplicate("Warner")


def _beach(i, name, aliases=()):
    return {"id": i, "name": name, "lat": -29.9, "lon": 31.0, "position": "city", "aliases": list(aliases)}


@pytest.mark.parametrize(
    "data",
    [
        {"beach": [_beach("a", "A"), _beach("a", "B")]},
        {"beach": [_beach("a", "A", ["X"]), _beach("b", "B", ["x"])]},
        {"beach": [_beach("a", "A")], "duplicates": {"C": "zzz"}},
        {"beach": [_beach("a", "A")], "duplicates": {"A": "a"}},
        {"beach": [_beach("Bad Id", "A")]},
        {"beach": [{**_beach("a", "A"), "lat": 10.0}]},
    ],
)
def test_inconsistent_registers_are_refused(data):
    with pytest.raises(ValidationError):
        Register.model_validate(data)


def test_by_id():
    assert register().by_id("north").name == "North"
    with pytest.raises(UnknownBeachError):
        register().by_id("nowhere")
