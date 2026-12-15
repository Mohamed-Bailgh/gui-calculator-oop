# OOP Python Calculator

![Python](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-orange)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![Tests](https://img.shields.io/badge/tests-22%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

A modern dark-themed desktop calculator built with **Python** and **Tkinter**, designed as an Object-Oriented Programming course project. The calculation engine is completely independent from the user interface, so the same logic can be tested, reused, or given a different front end.

<p align="center">
  <img src="docs/screenshot_keypad.png" alt="Calculator keypad" width="300">
  &nbsp;&nbsp;&nbsp;
  <img src="docs/screenshot_history.png" alt="Calculation history panel" width="300">
</p>

## Features

- **Operations:** addition, subtraction, multiplication, division, and power (`^`).
- **Correct precedence:** `^` first, then `×` and `÷`, then `+` and `-`. Power is right-associative (`2 ^ 3 ^ 2 = 512`).
- **Extra keys:** percent (`%`), square root (`√`), sign toggle (`±`), backspace, and clear.
- **History:** the last 50 calculations are saved. Click any item to reuse its result as the current number, or clear the list.
- **Accurate decimals:** uses Python's `Decimal`, so `0.1 + 0.2 = 0.3` (no floating-point surprises).
- **Safe error handling:** division by zero, oversized results, and invalid input (e.g. `√` of a negative number) show a clear message and recover on the next key press.
- **Modern interface:** rounded buttons with hover and pressed effects, a display card that shrinks long numbers to fit, and errors shown in red.
- **Mouse and keyboard input:** the matching key lights up when you type.
- **No third-party packages:** only the Python standard library.

## Getting Started

### Requirements

- Python **3.10** or newer.
- Tkinter (included with the standard Python installers for Windows and macOS).
  On Linux, install it with your package manager, for example:

  ```bash
  sudo apt install python3-tk
  ```

### Run the application

```bash
git clone https://github.com/Mohamed-Bailgh/gui-calculator-oop.git
cd gui-calculator-oop
python main.py
```

### Run the tests

```bash
python -m unittest discover -v
```

The suite (22 tests) covers the operations, precedence, power, percent, square root, sign toggle, history, chaining, decimals, negative numbers, input editing, invalid input, division by zero, and overflow protection. The tests exercise the engine only, so they do not need a display.

## Usage

### Keyboard shortcuts

| Calculator control | Keyboard | Description |
|---|---|---|
| `0`–`9` | `0`–`9` | Enter a digit |
| `.` | `.` | Decimal point |
| `+`, `−` | `+`, `-` | Addition, subtraction |
| `×`, `÷` | `*` or `x`, `/` | Multiplication, division |
| `^` | `^` | Power |
| `%` | `%` | Divide the current number by 100 |
| `√` | `r` | Square root of the current number |
| `±` | `n` | Toggle the sign of the current number |
| `=` | `Enter` | Calculate |
| `⌫` | `Backspace` | Delete the last character |
| `C` | `Esc` | Clear |
| History | `h` | Show or hide the history panel |

### Examples

| You type | Result |
|---|---|
| `2 + 3 × 4 =` | `14` |
| `2 + 3 ^ 2 =` | `11` |
| `2 ^ 3 ^ 2 =` | `512` |
| `200 + 50 % =` | `200.5` |
| `9 + 16 √ =` | `13` |
| `0.1 + 0.2 =` | `0.3` |
| `5 ÷ 0 =` | `Cannot divide by zero` |

## Project Structure

```text
oop-python-calculator/
├── main.py                # Application entry point
├── calculator.py          # Engine: state, expression evaluation, history
├── operations.py          # Abstract Operation and its concrete subclasses
├── gui.py                 # Window layout, keypad, history panel, event handlers
├── widgets.py             # Custom widgets: RoundButton and Display
├── test_calculator.py     # Unit tests
├── docs/                  # Screenshots and UML class diagram
├── pyproject.toml         # Project metadata
├── .gitignore
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Object-Oriented Design

| Concept | Where it is used |
|---|---|
| **Abstraction** | `Operation` is an abstract class that defines *what* an operation does (`execute`) without saying *how*. |
| **Inheritance** | `Add`, `Subtract`, `Multiply`, `Divide`, and `Power` extend `Operation`. `RoundButton` and `Display` extend `tkinter.Canvas`. |
| **Polymorphism** | `Calculator` calls `operation.execute(a, b)` on any operation without checking its type. |
| **Encapsulation** | `Calculator` keeps its state private (`__entry`, `__tokens`, `__result`, …) and exposes only read-only properties and user actions. |
| **Separation of concerns** | `calculator.py` and `operations.py` contain no GUI code; `gui.py` and `widgets.py` contain no calculation rules. |

Each operation declares its own `precedence` and `right_associative` flag, so adding a new operation means adding **one small class** and registering it. The evaluator does not need to change.

<p align="center">
  <img src="docs/uml_class_diagram.png" alt="UML class diagram" width="720">
</p>

### How an expression is evaluated

The engine stores the input as a list of tokens, `[number, operation, number, …]`. When `=` is pressed, it goes through the precedence levels from highest to lowest (`^`, then `×`/`÷`, then `+`/`-`) and applies each operation, left to right (right to left for `^`). The result of every step is checked against a limit (`1e100`) to protect against oversized values.

## Adding a New Operation

1. Create a subclass in `operations.py`:

   ```python
   class Modulo(Operation):
       symbol = "mod"
       precedence = 2

       def execute(self, a, b):
           if b == 0:
               raise ZeroDivisionError("Cannot divide by zero")
           return a % b
   ```

2. Register it in `Calculator.__init__` (`operations = (..., Modulo())`).
3. Add a button for it in `CalculatorGUI.BUTTONS`.
4. Add tests to `test_calculator.py`.

## Possible Improvements

- Memory keys (`M+`, `M-`, `MR`, `MC`).
- Parentheses in expressions.
- Light theme and a theme switcher.
- Save the history to a file between sessions.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first: keep the engine independent from the GUI, add tests for behavior changes, and run `python -m unittest discover -v` before opening a pull request.

## License

This project is released under the MIT License. See [LICENSE](LICENSE) for details.

## Author

**Mohamed Bailgh** · [GitHub](https://github.com/Mohamed-Bailgh)

Built as an Object-Oriented Programming course project.
