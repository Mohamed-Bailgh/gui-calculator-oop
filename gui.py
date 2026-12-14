"""Window layout, buttons, display and event handlers only."""
import tkinter as tk

from calculator import Calculator


class CalculatorGUI:
    BG, KEY, ORANGE, RED = "#1e1e1e", "#333333", "#ff9500", "#ff3b30"
    # (text, row, column, column span)
    BUTTONS = [
        ("C", 2, 0, 2), ("⌫", 2, 2, 1), ("÷", 2, 3, 1),
        ("7", 3, 0, 1), ("8", 3, 1, 1), ("9", 3, 2, 1), ("×", 3, 3, 1),
        ("4", 4, 0, 1), ("5", 4, 1, 1), ("6", 4, 2, 1), ("-", 4, 3, 1),
        ("1", 5, 0, 1), ("2", 5, 1, 1), ("3", 5, 2, 1), ("+", 5, 3, 1),
        ("0", 6, 0, 1), (".", 6, 1, 1), ("=", 6, 2, 2),
    ]
    KEYS = {"*": "×", "x": "×", "X": "×", "/": "÷", "\r": "=",
            "\x08": "⌫", "\x7f": "⌫", "\x1b": "C"}

    def __init__(self, root: tk.Tk, calculator: Calculator):
        self.root = root
        self.calculator = calculator
        root.title("CALCULATOR")
        root.geometry("350x550")
        root.minsize(300, 450)
        root.configure(bg=self.BG)
        self.__build_display()
        self.__build_buttons()
        root.bind("<Key>", self.on_key)
        self.refresh()

    def __build_display(self):
        self.expression_label = tk.Label(self.root, anchor="e", bg=self.BG,
                                         fg="#999999", font=("Arial", 14))
        self.expression_label.grid(row=0, column=0, columnspan=4,
                                   sticky="nsew", padx=10, pady=(15, 0))
        self.display_label = tk.Label(self.root, anchor="e", bg=self.BG,
                                      fg="white", width=1)
        self.display_label.grid(row=1, column=0, columnspan=4,
                                sticky="nsew", padx=10, pady=(0, 10))

    def __build_buttons(self):
        for text, row, column, span in self.BUTTONS:
            bg, fg = self.KEY, "white"
            if text == "=":
                bg = self.ORANGE
            elif text == "C":
                bg = self.RED
            elif text in "÷×-+":
                fg = self.ORANGE
            tk.Button(self.root, text=text, width=4, font=("Arial", 16, "bold"),
                      bg=bg, fg=fg, activebackground="#555555",
                      activeforeground="white", relief="flat", takefocus=False,
                      command=lambda t=text: self.on_press(t)
                      ).grid(row=row, column=column, columnspan=span,
                             sticky="nsew", padx=3, pady=3)
        for row in range(2, 7):
            self.root.grid_rowconfigure(row, weight=1, uniform="row")
        for column in range(4):
            self.root.grid_columnconfigure(column, weight=1, uniform="col")

    # ---------- event handlers ----------
    def on_press(self, key: str):
        if key.isdigit():
            self.calculator.input_digit(key)
        elif key == ".":
            self.calculator.input_decimal()
        elif key in ("+", "-", "×", "÷"):
            self.calculator.input_operator(key)
        elif key == "=":
            self.calculator.calculate()
        elif key == "C":
            self.calculator.clear()
        elif key == "⌫":
            self.calculator.backspace()
        self.refresh()

    def on_key(self, event):
        key = self.KEYS.get(event.char, event.char)
        if key in {button[0] for button in self.BUTTONS}:
            self.on_press(key)

    def refresh(self):
        text = self.calculator.display
        size = 34 if len(text) <= 11 else 22 if len(text) <= 18 else 16
        self.display_label.config(text=text, font=("Arial", size))
        self.expression_label.config(text=self.calculator.expression[-32:])
