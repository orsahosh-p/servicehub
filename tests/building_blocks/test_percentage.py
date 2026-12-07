import dataclasses
from decimal import Decimal

import pytest

from building_blocks.errors import DomainError, InvalidPercentageError
from building_blocks.money import Money
from building_blocks.percentage import Percentage


# ---------- створення і валідація ----------

def test_create_directly_from_decimal():
    p = Percentage(Decimal("15"))
    assert p.value == Decimal("15")


@pytest.mark.parametrize("bad_value", [15, "15", 15.0, None])
def test_constructor_accepts_only_decimal(bad_value):
    with pytest.raises(TypeError):
        Percentage(bad_value)


@pytest.mark.parametrize("value", ["0", "100", "0.01", "99.99", "50"])
def test_boundaries_are_valid(value):
    assert Percentage.of(value).value == Decimal(value)


@pytest.mark.parametrize("value", ["-1", "-0.01", "100.01", "1000"])
def test_out_of_range_raises(value):
    with pytest.raises(InvalidPercentageError):
        Percentage.of(value)


def test_invalid_percentage_error_is_domain_error():
    assert issubclass(InvalidPercentageError, DomainError)


def test_percentage_is_immutable():
    p = Percentage.of("15")
    with pytest.raises(dataclasses.FrozenInstanceError):
        p.value = Decimal("20")


# ---------- конструктори ----------

@pytest.mark.parametrize("value", ["15", 15, Decimal("15")])
def test_of_accepts_str_int_decimal(value):
    assert Percentage.of(value) == Percentage(Decimal("15"))


@pytest.mark.parametrize("bad_value", [15.0, True])
def test_of_rejects_float_and_bool(bad_value):
    with pytest.raises(TypeError):
        Percentage.of(bad_value)


@pytest.mark.parametrize(
    ("fraction", "expected"),
    [
        ("0.15", "15"),
        ("0.125", "12.5"),
        ("0", "0"),
        ("1", "100"),
        (Decimal("0.5"), "50"),
    ],
)
def test_from_fraction(fraction, expected):
    assert Percentage.from_fraction(fraction) == Percentage.of(expected)


def test_from_fraction_rejects_float():
    with pytest.raises(TypeError):
        Percentage.from_fraction(0.15)


def test_from_fraction_out_of_range_raises():
    with pytest.raises(InvalidPercentageError):
        Percentage.from_fraction("1.5")


def test_of_and_from_fraction_are_equal():
    assert Percentage.of("15") == Percentage.from_fraction("0.15")


def test_equal_percentages_have_same_hash():
    assert len({Percentage.of("15"), Percentage.of("15.0"), Percentage.from_fraction("0.15")}) == 1


def test_of_returns_subclass():
    class Commission(Percentage):
        pass

    assert type(Commission.of("15")) is Commission


# ---------- apply_to ----------

@pytest.mark.parametrize(
    ("percent", "cents", "expected_cents"),
    [
        ("15", 1000, 150),
        ("10", 999, 100),     # 99.9  → 100
        ("15", 333, 50),      # 49.95 → 50 (половина вгору)
        ("12.5", 1000, 125),
        ("0", 1000, 0),
        ("100", 1000, 1000),
        ("50", 1, 1),         # 0.5 цента → 1
        ("15", 0, 0),
    ],
)
def test_apply_to(percent, cents, expected_cents):
    assert Percentage.of(percent).apply_to(Money(cents)) == Money(expected_cents)


def test_apply_to_keeps_currency():
    result = Percentage.of("15").apply_to(Money(1000, "USD"))
    assert result == Money(150, "USD")


def test_apply_to_does_not_change_original_money():
    money = Money(1000)
    Percentage.of("15").apply_to(money)
    assert money == Money(1000)


# ---------- add_to (надбавка) ----------

@pytest.mark.parametrize(
    ("percent", "cents", "expected_cents"),
    [
        ("25", 1000, 1250),
        ("0", 1000, 1000),
        ("100", 1000, 2000),
        ("15", 333, 383),   # 333 + 50
    ],
)
def test_add_to(percent, cents, expected_cents):
    assert Percentage.of(percent).add_to(Money(cents)) == Money(expected_cents)


def test_add_to_keeps_currency():
    assert Percentage.of("25").add_to(Money(1000, "USD")).currency == "USD"


# ---------- subtract_from (знижка) ----------

@pytest.mark.parametrize(
    ("percent", "cents", "expected_cents"),
    [
        ("10", 1000, 900),
        ("0", 1000, 1000),
        ("100", 1000, 0),
        ("15", 333, 283),   # 333 - 50
    ],
)
def test_subtract_from(percent, cents, expected_cents):
    assert Percentage.of(percent).subtract_from(Money(cents)) == Money(expected_cents)


def test_subtract_from_keeps_currency():
    assert Percentage.of("10").subtract_from(Money(1000, "USD")).currency == "USD"


# ---------- порівняння ----------

def test_comparisons():
    small, big = Percentage.of("10"), Percentage.of("25")
    assert small < big
    assert big > small
    assert small <= Percentage.of("10")
    assert big >= small


def test_sorting():
    items = [Percentage.of("25"), Percentage.of("5"), Percentage.of("15")]
    assert sorted(items) == [Percentage.of("5"), Percentage.of("15"), Percentage.of("25")]


def test_compare_with_number_raises():
    with pytest.raises(TypeError):
        Percentage.of("10") < 20


def test_not_equal_to_plain_decimal():
    assert Percentage.of("15") != Decimal("15")


# ---------- str ----------

@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("15", "15%"),
        ("12.5", "12.5%"),
        ("12.50", "12.5%"),
        ("0", "0%"),
        ("100", "100%"),
        ("0.01", "0.01%"),
    ],
)
def test_str(value, expected):
    assert str(Percentage.of(value)) == expected