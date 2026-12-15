"""Arithmetic operations (no GUI code here)."""
from abc import ABC, abstractmethod
from decimal import Decimal, Overflow


class Operation(ABC):
    """Common interface: WHAT an operation does, not how."""
    symbol = ""
    precedence = 1                 # higher number = evaluated first
    right_associative = False      # True for operations like 2 ^ 3 ^ 2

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


class Power(Operation):
    symbol = "^"
    precedence = 3
    right_associative = True

    def execute(self, a, b):
        try:
            return a ** b
        except Overflow:
            raise OverflowError from None
