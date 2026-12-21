"""Custom exceptions for QuantLab."""


class OrderRejectedError(ValueError):
    """Base exception for expected financial rejections."""


class InsufficientCashError(OrderRejectedError):
    """Raised when available cash cannot cover a transaction."""


class InsufficientPositionError(OrderRejectedError):
    """Raised when a sell quantity exceeds the available position."""


# Compatibility for callers using the previous base name.
FinancialRejection = OrderRejectedError
