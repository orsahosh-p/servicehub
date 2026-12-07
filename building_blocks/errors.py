

class DomainError(Exception):
    pass


class CurrencyMismatchError(DomainError):
    pass


class NegativeMoneyError(DomainError):
    pass


class InvalidPercentageError(DomainError):
    pass

