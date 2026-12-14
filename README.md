# OOP Python Calculator

A desktop calculator built with Python and Tkinter for an Object-Oriented Programming course project.

The project demonstrates clean separation of responsibilities, abstraction, inheritance, polymorphism, decimal arithmetic, keyboard interaction, and automated testing in a small maintainable application.

## Features

- Addition, subtraction, multiplication, and division.
- Standard operator precedence: multiplication and division are evaluated before addition and subtraction.
- Decimal arithmetic with Python's `Decimal` type.
- Mouse and keyboard input.
- Editing controls: backspace, clear, decimal point, and negative numbers.
- Friendly handling of division by zero and oversized results.
- Automated tests for operations, expression evaluation, input editing, and error recovery.
- UML class diagram documenting the object-oriented design.

## Project Structure

```text
calculator/
├── calculator.py          # Calculation state and expression evaluation
├── operations.py          # Abstract operation and concrete operations
├── gui.py                 # Tkinter window, controls, and event handlers
├── main.py                # Application entry point
├── test_calculator.py     # Unit tests
├── uml_class_diagram.png  # UML class diagram
├── pyproject.toml         # Project metadata and tool configuration
├── .github/workflows/     # Continuous-integration workflow
├── .gitignore             # Python, IDE, and OS exclusions
├── CONTRIBUTING.md        # Contribution and academic-project guidelines
└── LICENSE                # MIT License
```

## Requirements

- Python 3.10 or newer.
- Tkinter, normally included with standard Python installations.
- No third-party runtime packages are required.

## Run the Application

From the project directory:

```bash
python main.py
```

A calculator window will open. On Linux, install the Tkinter package provided by your distribution if it is not already available.

## Run the Tests

```bash
python -m unittest discover -v
```

The test suite covers arithmetic operations, operator precedence, chaining, decimal values, negative numbers, input editing, invalid input, division by zero, and large-result protection.

## Keyboard Controls

| Calculator control | Keyboard input | Description |
|---|---|---|
| `0`–`9` | `0`–`9` | Enter a digit |
| `.` | `.` | Enter a decimal point |
| `+`, `-` | `+`, `-` | Select addition or subtraction |
| `×`, `÷` | `*`/`x`, `/` | Select multiplication or division |
| `=` | `Enter` | Calculate the result |
| `⌫` | `Backspace` | Delete the last input character |
| `C` | `Esc` | Clear the calculator |

## OOP Design

- `Operation` defines the common interface for arithmetic operations.
- `Add`, `Subtract`, `Multiply`, and `Divide` specialize that interface through inheritance and polymorphism.
- `Calculator` owns the calculation state and evaluation rules independently of the GUI.
- `CalculatorGUI` handles presentation and user interaction only.
- This separation keeps the calculation engine testable and the interface easy to evolve.

## Example

```text
2 + 3 × 4 = 14
```

## Academic Context

This repository is intended for educational use as an Object-Oriented Programming course project. It is structured to make the design decisions, responsibilities, and verification steps easy to review.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE) for details.
