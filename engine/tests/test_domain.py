import pytest
from hypothesis import given
from hypothesis import strategies as st

from swimrisk.domain import Measurement, Qualifier


@pytest.mark.parametrize(
    ("text", "value", "qualifier"),
    [
        ("230", 230, "="),
        ("<10", 10, "<"),
        ("> 24196", 24196, ">"),
        ("24 196", 24196, "="),
        ("2,419", 2419, "="),
        (" 0 ", 0, "="),
    ],
)
def test_parse(text, value, qualifier):
    m = Measurement.parse(text)
    assert (m.value, m.qualifier) == (value, Qualifier(qualifier))


@pytest.mark.parametrize("text", ["", "abc", "10.5", "-5", "<", "1 2", "<0", "TNTC", "12,34"])
def test_parse_refuses_anything_that_is_not_a_count(text):
    with pytest.raises(ValueError):
        Measurement.parse(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [("499", False), ("500", True), ("<10", False), ("<500", False), ("<1000", None), (">24196", True), (">100", None)],
)
def test_unsafe_respects_limits(text, expected):
    assert Measurement.parse(text).at_or_above(500) is expected


@given(st.integers(min_value=1, max_value=10**7), st.sampled_from(["", "<", ">"]))
def test_printing_then_reading_gives_the_same_count(value, sign):
    m = Measurement.parse(f"{sign}{value}")
    assert Measurement.parse(str(m)) == m
