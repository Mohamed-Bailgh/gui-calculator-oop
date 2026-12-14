"""Run with:  python -m unittest -v"""
import unittest
from decimal import Decimal

from calculator import Calculator
from operations import Add, Divide, Multiply, Operation, Subtract


def run(keys):
    """Press the keys one by one and return the calculator."""
    calc = Calculator()
    press(calc, keys)
    return calc


def press(calc, keys):
    for key in keys:
        if key.isdigit():
            calc.input_digit(key)
        elif key == ".":
            calc.input_decimal()
        elif key == "=":
            calc.calculate()
        elif key == "<":
            calc.backspace()
        elif key == "C":
            calc.clear()
        else:
            calc.input_operator(key)


class TestOperations(unittest.TestCase):
    def test_each_operation(self):
        a, b = Decimal(8), Decimal(2)
        for operation, expected in ((Add(), 10), (Subtract(), 6),
                                    (Multiply(), 16), (Divide(), 4)):
            self.assertEqual(operation.execute(a, b), expected)

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            Divide().execute(Decimal(1), Decimal(0))

    def test_operation_is_abstract(self):
        with self.assertRaises(TypeError):
            Operation()


class TestCalculator(unittest.TestCase):
    def check(self, keys, expected):
        self.assertEqual(run(keys).display, expected, keys)

    def test_basic_and_decimals(self):
        self.check("12+30=", "42")
        self.check("0.1+0.2=", "0.3")
        self.check("1÷3×3=", "1")

    def test_chaining_and_precedence(self):
        self.check("2+3×4=", "14")
        self.check("10-4-3=", "3")
        self.check("2+3=×4=", "20")

    def test_consecutive_and_trailing_operators(self):
        self.check("5+×3=", "15")
        self.check("5××3=", "15")
        self.check("5+=", "5")

    def test_negative_numbers(self):
        self.check("-5+2=", "-3")
        self.check("3-8=", "-5")

    def test_input_editing(self):
        self.check("007", "7")
        self.check("1..5", "1.5")
        self.check(".5", "0.5")
        self.check("123<", "12")
        self.check("9+9C", "0")
        self.check("2+3=7", "7")

    def test_zero_division_and_recovery(self):
        for keys in ("5÷0=", "0÷0="):
            self.check(keys, "Cannot divide by zero")
        self.check("5÷0=8", "8")

    def test_large_and_small_results(self):
        self.check("1÷100000=", "0.00001")
        self.check("1÷100000=+1=", "1.00001")
        calc = run("999999999999999")
        for _ in range(8):
            press(calc, "×999999999999999")
        calc.calculate()
        self.assertEqual(calc.display, "Result too large")

    def test_running_expression(self):
        self.assertEqual(run("12+3×").expression, "12 + 3 ×")
        self.assertEqual(run("1+2=").expression, "1 + 2 =")

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            Calculator().input_digit("a")
        with self.assertRaises(ValueError):
            Calculator().input_operator("^")


if __name__ == "__main__":
    unittest.main()
