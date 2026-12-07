from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from functools import total_ordering
from typing import Self

from building_blocks.errors import CurrencyMismatchError, NegativeMoneyError

_CURRENCY_RE = re.compile(r"[A-Z]{3}")
_ONE_CENT = Decimal("1")


@total_ordering
@dataclass(frozen=True, slots=True)
class Money:
    cents: int
    currency: str = "EUR"

    def __post_init__(self) -> None:
        if type(self.cents) is not int:
            raise TypeError(f"cents must be int, got {type(self.cents).__name__}")
        if self.cents < 0:
            raise NegativeMoneyError(f"Money cannot be negative: {self.cents}")
        if not isinstance(self.currency, str) or not _CURRENCY_RE.fullmatch(self.currency):
            raise ValueError(f"Invalid currency: {self.currency!r}")

    @classmethod
    def from_decimal(cls, value: str | int | Decimal, currency: str = "EUR") -> Self:
        if isinstance(value, float):
            raise TypeError("Use str or Decimal, not float")
        cents = (Decimal(value) * 100).quantize(_ONE_CENT, rounding=ROUND_HALF_UP)
        return cls(int(cents), currency)

    def _ensure_same_currency(self, other: Money) -> None:
        if self.currency != other.currency:
            raise CurrencyMismatchError(f"{self.currency} vs {other.currency}")

    def __add__(self, other: object) -> Money:
        if not isinstance(other, Money):
            return NotImplemented
        self._ensure_same_currency(other)
        return Money(self.cents + other.cents, self.currency)

    def __sub__(self, other: object) -> Money:
        if not isinstance(other, Money):
            return NotImplemented
        self._ensure_same_currency(other)
        return Money(self.cents - other.cents, self.currency)

    def __mul__(self, factor: object) -> Money:
        if isinstance(factor, bool) or not isinstance(factor, int | float | Decimal):
            return NotImplemented
        result = (Decimal(self.cents) * Decimal(str(factor))).quantize(
            _ONE_CENT, rounding=ROUND_HALF_UP
        )
        return Money(int(result), self.currency)

    __rmul__ = __mul__

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        self._ensure_same_currency(other)
        return self.cents < other.cents

    def __str__(self) -> str:
        return f"{Decimal(self.cents) / 100:.2f} {self.currency}"

    def allocate(self, n: int) -> list[Money]:
        if type(n) is not int or n <= 0:
            raise ValueError("n must be a positive integer")
        base, remainder = divmod(self.cents, n)
        return [Money(base + (1 if i < remainder else 0), self.currency) for i in range(n)]