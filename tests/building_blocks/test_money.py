from platform import python_branch

import pytest

from building_blocks.errors import NegativeMoneyError
from building_blocks.money import Money

def test_money_init():

    m1 = Money(1000, "EUR")

    assert m1.cents == 1000
    assert m1.currency == "EUR"

    with pytest.raises(TypeError):
        Money(12.34, "EUR")

    with pytest.raises(TypeError):
        Money("12.34", "EUR")

    with pytest.raises(NegativeMoneyError):
            Money(-10, "EUR")

    with pytest.raises(ValueError):
        Money(1000, "Eur")


def test_money_arithmetics():

    m1 = Money(1000, "EUR")
    m2 = Money(1000, "EUR")
    m3 = Money(2000, "EUR")

    assert m1 + m2 == m3
    assert m3 - m1 == m2
    assert m1 * 2 == m3
    assert m3.allocate(2)[0] == m1

def test_money_comparison():
    a = Money(1000, "EUR")
    b = Money(1500, "EUR")
    c = Money(1000, "EUR")

    assert a < b
    assert b > a
    assert a == c
    assert a != b

def test_money_str():
    assert str(Money(1235)) == "12.35 EUR"