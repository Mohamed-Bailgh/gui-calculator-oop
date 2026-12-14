# GUI Digital Calculator

A university OOP project: a Tkinter desktop calculator whose engine is separate from the GUI.

![Screenshot](docs/screenshot.png)

## Run
Requires Python 3 with Tkinter (no extra packages).

    python main.py              # start the calculator
    python -m unittest -v       # run the tests

## User guide
| Button | Keyboard | Action |
|---|---|---|
| 0-9, . | same | Enter a number (up to 15 digits) |
| + - × ÷ | + - * / | Choose an operation |
| = | Enter | Show the result |
| ⌫ | Backspace | Delete the last typed character |
| C | Esc | Clear everything |

- × and ÷ are applied before + and - (2 + 3 × 4 = 14).
- Pressing two operators in a row keeps the last one.
- To start with a negative number, press - first.
- After a result, press an operator to continue, or a digit to start again.
- Errors (division by zero, result too large) are cleared by C or by typing a new number.

## Files
- `operations.py`: abstract `Operation` and its four subclasses
- `calculator.py`: engine and private state
- `gui.py`: window and event handlers
- `main.py`: entry point
- `test_calculator.py`: test cases
- `docs/`: UML class diagram and screenshot

## OOP concepts
- **Abstraction:** `Operation` defines what an operation does.
- **Inheritance and polymorphism:** each subclass overrides `execute()`.
- **Encapsulation:** the calculator state is private.
- **Separation of concerns:** the logic does not depend on the GUI.

## UML class diagram
![UML class diagram](docs/uml_class_diagram.png)
