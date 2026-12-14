"""Core engine: holds the state and applies operations. Independent of the GUI."""
from decimal import Context, Decimal

from operations import Add, Divide, Multiply, Operation, Subtract


class Calculator:
    MAX_DIGITS = 15
    LIMIT = Decimal("1e100")

    def __init__(self):
        operations = (Add(), Subtract(), Multiply(), Divide())
        self.__operations = {op.symbol: op for op in operations}
        self.clear()

    # ---------- read-only state ----------
    @property
    def display(self) -> str:
        """Current input, last number, result or error message."""
        if self.__error:
            return self.__error
        if self.__entry:
            return self.__entry
        if self.__result is not None:
            return self.format_number(self.__result)
        if self.__tokens:
            return self.format_number(self.__tokens[-2])
        return "0"

    @property
    def expression(self) -> str:
        """The running expression."""
        return self.__history or self.__to_text(self.__tokens)

    # ---------- user actions ----------
    def clear(self):
        self.__entry = ""      # number being typed
        self.__tokens = []     # [number, operation, number, operation, ...]
        self.__result = None
        self.__history = ""
        self.__error = ""

    def input_digit(self, digit: str):
        if len(digit) != 1 or digit not in "0123456789":
            raise ValueError(f"Invalid digit: {digit!r}")
        self.__start_new_entry()
        if self.__entry in ("0", "-0"):
            self.__entry = self.__entry[:-1] + digit      # no leading zeros
        elif sum(c.isdigit() for c in self.__entry) < self.MAX_DIGITS:
            self.__entry += digit

    def input_decimal(self):
        self.__start_new_entry()
        if "." not in self.__entry:
            if self.__entry in ("", "-"):
                self.__entry += "0"
            self.__entry += "."

    def input_operator(self, symbol: str):
        if symbol not in self.__operations:
            raise ValueError(f"Invalid operator: {symbol!r}")
        if self.__error:
            return
        operation = self.__operations[symbol]
        if self.__result is not None:                 # continue from the result
            self.__tokens = [self.__result, operation]
            self.__result = None
            self.__history = ""
        elif self.__entry not in ("", "-"):
            self.__tokens += [Decimal(self.__entry), operation]
            self.__entry = ""
        elif self.__tokens:                           # consecutive operators:
            self.__tokens[-1] = operation             # the last one wins
        else:                                         # leading minus = negative
            self.__entry = "-" if symbol == "-" else ""

    def calculate(self):
        if self.__error or self.__result is not None:
            return
        tokens = list(self.__tokens)
        if self.__entry not in ("", "-"):
            tokens.append(Decimal(self.__entry))
        elif tokens:
            tokens.pop()                              # ignore trailing operator
        else:
            return
        self.__history = self.__to_text(tokens) + " ="
        self.__tokens = []
        self.__entry = ""
        try:
            self.__result = self.__evaluate(tokens)
        except ZeroDivisionError:
            self.__error = "Cannot divide by zero"
        except OverflowError:
            self.__error = "Result too large"

    def backspace(self):
        if self.__error:
            self.clear()
        elif self.__result is None:
            self.__entry = self.__entry[:-1]

    # ---------- private helpers ----------
    def __start_new_entry(self):
        if self.__error or self.__result is not None:
            self.clear()

    def __evaluate(self, tokens):
        """Apply × and ÷ first, then + and - from left to right."""
        values = [tokens[0]]
        pending = []
        for operation, number in zip(tokens[1::2], tokens[2::2]):
            if operation.precedence == 2:
                values[-1] = self.__apply(operation, values[-1], number)
            else:
                pending.append(operation)
                values.append(number)
        result = values[0]
        for operation, number in zip(pending, values[1:]):
            result = self.__apply(operation, result, number)
        return result

    def __apply(self, operation: Operation, a, b):
        result = operation.execute(a, b)              # polymorphism
        if abs(result) >= self.LIMIT:
            raise OverflowError
        return result

    def __to_text(self, tokens):
        return " ".join(
            t.symbol if isinstance(t, Operation) else self.format_number(t)
            for t in tokens
        )

    @staticmethod
    def format_number(value: Decimal) -> str:
        value = Context(prec=15).plus(value).normalize()
        if value == 0:
            return "0"
        if value.adjusted() >= 15 or value.adjusted() <= -10:
            return f"{value:E}"
        return f"{value:f}"
