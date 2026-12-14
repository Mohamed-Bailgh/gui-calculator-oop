"""Arithmetic operations (no GUI code here)."""
from abc import ABC, abstractmethod
from decimal import Decimal


class Operation(ABC):
    """Common interface: WHAT an operation does, not how."""
    symbol = ""
    precedence = 1

    @abstractmethod
    def execute(self, a: Decimal, b: Decimal) -> Decimal:
        """Return the result of applying the operation to a and b."""


class Add(Operation):
    symbol = "+"

    def execute(self, a, b):
        return a + b


class Subtract(Operation):
    symbol = "-"

    def execute(self, a, b):
        return a - b


class Multiply(Operation):
    symbol = "×"
    precedence = 2

    def execute(self, a, b):
        return a * b


class Divide(Operation):
    symbol = "÷"
    precedence = 2

    def execute(self, a, b):
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return a / b
