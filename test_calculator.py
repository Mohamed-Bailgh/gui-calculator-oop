"""Run with:  python -m unittest -v"""
import unittest
from decimal import Decimal

from calculator import Calculator
from operations import Add, Divide, Multiply, Operation, Power, Subtract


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
        elif key == "n":
            calc.negate()
        elif key == "%":
            calc.percent()
        elif key == "r":
            calc.square_root()
        elif key == "h":                # recall the newest history item
            calc.recall(0)
        else:
            calc.input_operator(key)


class TestOperations(unittest.TestCase):
    def test_each_operation(self):
        a, b = Decimal(8), Decimal(2)
        for operation, expected in ((Add(), 10), (Subtract(), 6),
                                    (Multiply(), 16), (Divide(), 4),
                                    (Power(), 64)):
            self.assertEqual(operation.execute(a, b), expected)

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            Divide().execute(Decimal(1), Decimal(0))

    def test_power_overflow(self):
        with self.assertRaises(OverflowError):
            Power().execute(Decimal(2), Decimal(10 ** 15))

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

    def test_error_flag(self):
        self.assertTrue(run("5÷0=").has_error)
        self.assertFalse(run("5÷1=").has_error)
        self.assertFalse(run("5÷0=C").has_error)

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

    def test_power_and_precedence(self):
        self.check("2^10=", "1024")
        self.check("2+3^2=", "11")
        self.check("2×3^2=", "18")
        self.check("2^3^2=", "512")              # right-associative
        self.check("9^0.5=", "3")

    def test_power_errors(self):
        self.check("0^0=", "Invalid input")
        self.check("0^1-=", "0")
        self.check("2^99999999=", "Result too large")
        self.check("10^200=", "Result too large")

    def test_negate(self):
        self.check("5n", "-5")
        self.check("5nn", "5")
        self.check("n5", "-5")
        self.check("5n+2=", "-3")
        self.check("5+3n=", "2")
        self.check("2×3=n", "-6")
        self.check("0n", "-0")                   # still editable text

    def test_percent(self):
        self.check("50%", "0.5")
        self.check("200+50%=", "200.5")
        self.check("1%%", "0.0001")
        self.check("50=%", "0.5")
        self.check("%", "0")

    def test_square_root(self):
        self.check("16r", "4")
        self.check("2r", "1.4142135623731")
        self.check("9+16r=", "13")
        self.check("0r", "0")
        self.check("9=r", "3")
        self.check("5nr", "Invalid input")
        self.check("5nr8", "8")                  # error is cleared by typing
        self.check("5nrr", "Invalid input")

    def test_history(self):
        calc = run("2+3=C9^2=C1÷0=C7=C16r=")
        self.assertEqual(calc.history, [("9 ^ 2 =", "81"), ("2 + 3 =", "5")])
        calc.clear()                                 # C keeps the history
        self.assertEqual(len(calc.history), 2)
        calc.clear_history()
        self.assertEqual(calc.history, [])

    def test_history_keeps_latest_only(self):
        calc = Calculator()
        for number in range(Calculator.MAX_HISTORY + 5):
            press(calc, f"{number}+1=C")
        self.assertEqual(len(calc.history), Calculator.MAX_HISTORY)
        self.assertEqual(calc.history[0], ("54 + 1 =", "55"))   # newest first

    def test_recall_from_history(self):
        calc = run("2+3=C")
        calc.recall(0)
        self.assertEqual(calc.display, "5")
        press(calc, "×4=")
        self.assertEqual(calc.display, "20")
        self.check("2+3=Ch+1=", "6")                 # reuse as a new number
        self.check("2+3=h", "5")                     # replaces a shown result
        with self.assertRaises(IndexError):
            Calculator().recall(0)

    def test_running_expression(self):
        self.assertEqual(run("12+3×").expression, "12 + 3 ×")
        self.assertEqual(run("1+2=").expression, "1 + 2 =")

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            Calculator().input_digit("a")
        with self.assertRaises(ValueError):
            Calculator().input_operator("%")


if __name__ == "__main__":
    unittest.main()
