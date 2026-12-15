"""Core engine: holds the state and applies operations. Independent of the GUI."""
from decimal import Context, Decimal, InvalidOperation

from operations import Add, Divide, Multiply, Operation, Power, Subtract


class Calculator:
    MAX_DIGITS = 15
    MAX_HISTORY = 50
    LIMIT = Decimal("1e100")

    def __init__(self):
        operations = (Add(), Subtract(), Multiply(), Divide(), Power())
        self.__operations = {op.symbol: op for op in operations}
        self.__log = []        # [(expression, Decimal result)], oldest first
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

    @property
    def has_error(self) -> bool:
        return bool(self.__error)

    @property
    def history(self) -> list[tuple[str, str]]:
        """Finished calculations as (expression, result) text, newest first."""
        return [(expression, self.format_number(result))
                for expression, result in reversed(self.__log)]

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
            if len(tokens) > 1:                           # a real calculation
                self.__log.append((self.__history, self.__result))
                del self.__log[:-self.MAX_HISTORY]        # keep the latest
        except ZeroDivisionError:
            self.__error = "Cannot divide by zero"
        except OverflowError:
            self.__error = "Result too large"
        except InvalidOperation:
            self.__error = "Invalid input"

    def recall(self, index: int):
        """Use a number from history (index as in `history`) as the entry."""
        if not 0 <= index < len(self.__log):
            raise IndexError(f"No history item: {index}")
        self.__start_new_entry()
        _, value = self.__log[-1 - index]
        self.__entry = self.__plain_text(value)

    def clear_history(self):
        self.__log.clear()

    def negate(self):
        """Toggle the sign (±) of the current number."""
        if self.__error:
            return
        if self.__result is not None:
            self.__history = f"-({self.format_number(self.__result)}) ="
            self.__result = -self.__result
        elif self.__entry.startswith("-"):
            self.__entry = self.__entry[1:]
        else:
            self.__entry = "-" + self.__entry

    def percent(self):
        """Turn the current number into a percentage (divide it by 100)."""
        self.__transform(lambda value: value / 100, "{}%")

    def square_root(self):
        """Replace the current number by its square root."""
        self.__transform(lambda value: value.sqrt(Context(prec=15)), "√({})")

    def backspace(self):
        if self.__error:
            self.clear()
        elif self.__result is None:
            self.__entry = self.__entry[:-1]

    # ---------- private helpers ----------
    def __start_new_entry(self):
        if self.__error or self.__result is not None:
            self.clear()

    def __current_value(self):
        """The number typed now, else the last result, else None."""
        if self.__entry not in ("", "-"):
            return Decimal(self.__entry)
        return self.__result

    def __transform(self, function, label: str):
        """Apply a one-number function (%, √) to the current number."""
        value = self.__current_value()
        if self.__error or value is None:
            return
        try:
            new_value = function(value)
        except InvalidOperation:
            self.__error = "Invalid input"
            return
        if new_value == 0:
            new_value = Decimal(0)                    # avoid "-0"
        if self.__entry not in ("", "-"):
            self.__entry = self.__plain_text(new_value)   # keep editing it
        else:
            self.__history = label.format(self.format_number(value)) + " ="
            self.__result = new_value

    def __evaluate(self, tokens):
        """Apply ^ first, then × and ÷, then + and - (left to right)."""
        tokens = list(tokens)
        for level in (3, 2, 1):
            while True:
                positions = [i for i in range(1, len(tokens), 2)
                             if tokens[i].precedence == level]
                if not positions:
                    break
                i = positions[-1] if tokens[positions[0]].right_associative \
                    else positions[0]
                tokens[i - 1:i + 2] = [self.__apply(tokens[i], tokens[i - 1],
                                                    tokens[i + 1])]
        return tokens[0]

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
    def __plain_text(value: Decimal) -> str:
        """Number as editable text (no exponent), rounded to 15 digits."""
        return f"{Context(prec=15).plus(value).normalize():f}"

    @staticmethod
    def format_number(value: Decimal) -> str:
        value = Context(prec=15).plus(value).normalize()
        if value == 0:
            return "0"
        if value.adjusted() >= 15 or value.adjusted() <= -10:
            return f"{value:E}"
        return f"{value:f}"
