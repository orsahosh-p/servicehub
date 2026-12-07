from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from building_blocks.errors import InvalidPercentageError
from building_blocks.money import Money


@dataclass(frozen=True, slots=True, order=True)
class Percentage:
    value: Decimal

    def __post_init__(self) -> None:

        if not isinstance(self.value, Decimal):
            raise TypeError("Invalid type of value")

        if not self.value.is_finite():
            raise ValueError("Value must be finite")

        if not Decimal(0) <= self.value <= Decimal(100):
            raise InvalidPercentageError("Value must be from 0 to 100")


    @classmethod
    def of(cls, value: int | str | Decimal):
        if isinstance(value, bool) or not isinstance(value, (int, str, Decimal)):
            raise TypeError("Value must be int, str or decimal")

        if isinstance(value, Decimal):
            return cls(value)

        try:
            decimal_value = Decimal(str(value))
        except InvalidOperation:
            raise ValueError("Invalid decimal value") from None

        return cls(decimal_value)

    @classmethod
    def from_fraction(cls, value: str | Decimal):
        if not isinstance(value, (str, Decimal)):
            raise TypeError("Value must be str or decimal")

        if isinstance(value, Decimal):
            return cls(value * 100)

        decimal_value = cls.of(value).value

        if not decimal_value.is_finite():
            raise ValueError("Value must be finite")

        if not Decimal(0) <= decimal_value <= Decimal(1):
            raise InvalidPercentageError("Value must be from 0 to 1")

        return cls(decimal_value * 100)

    def apply_to(self, value: Money):

        if not isinstance(value, Money):
            raise TypeError("Value must be Money")

        return value * (self.value / 100)

    def add_to(self, value: Money):

        return value + self.apply_to(value)

    def subtract_from(self, value: Money):

        return value - self.apply_to(value)

    def __str__(self) -> str:
        return f"{self.value.normalize():f}%"








