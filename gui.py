"""Window layout, buttons, display and event handlers only."""
import tkinter as tk
from tkinter import font as tkfont

from calculator import Calculator
from widgets import Display, RoundButton, clock_icon, keypad_icon


class CalculatorGUI:
    # ---------- look ----------
    WINDOW, CARD = "#14151a", "#1e2027"
    TEXT, MUTED, ERROR, ORANGE = "#f2f2f7", "#8e8e99", "#ff6b6b", "#ff9f0a"
    # style: (normal, hover, pressed, text colour)
    STYLES = {
        "num":    ("#2a2d36", "#363a46", "#454a59", TEXT),
        "fn":     ("#3d414d", "#4a4f5d", "#5a6071", TEXT),
        "op":     ("#3a2d16", "#4b3a1c", "#614a22", ORANGE),
        "clear":  ("#3d2226", "#4f2a2f", "#64343a", "#ff453a"),
        "equals": (ORANGE, "#ffb340", "#e08600", "#ffffff"),
    }
    FONT_SIZES = {"num": 20, "fn": 18, "op": 24, "clear": 18, "equals": 26}
    LABELS = {"-": "−"}                       # nicer minus sign on the key
    PAD = 12                                  # margin around the window

    # ---------- keypad ----------
    OPERATORS = ("+", "-", "×", "÷", "^")
    # (key, row, column, column span, style)
    BUTTONS = [
        ("C", 0, 0, 1, "clear"), ("√", 0, 1, 1, "fn"),
        ("^", 0, 2, 1, "fn"), ("%", 0, 3, 1, "fn"),
        ("7", 1, 0, 1, "num"), ("8", 1, 1, 1, "num"),
        ("9", 1, 2, 1, "num"), ("÷", 1, 3, 1, "op"),
        ("4", 2, 0, 1, "num"), ("5", 2, 1, 1, "num"),
        ("6", 2, 2, 1, "num"), ("×", 2, 3, 1, "op"),
        ("1", 3, 0, 1, "num"), ("2", 3, 1, 1, "num"),
        ("3", 3, 2, 1, "num"), ("-", 3, 3, 1, "op"),
        ("±", 4, 0, 1, "fn"), ("0", 4, 1, 1, "num"),
        (".", 4, 2, 1, "num"), ("+", 4, 3, 1, "op"),
        ("⌫", 5, 0, 2, "fn"), ("=", 5, 2, 2, "equals"),
    ]
    SYMBOLS = ("√", "⌫", "±")                 # need a font with math symbols
    KEYS = {"*": "×", "x": "×", "X": "×", "/": "÷", "\r": "=",
            "\x08": "⌫", "\x7f": "⌫", "\x1b": "C", "r": "√", "n": "±"}

    def __init__(self, root: tk.Tk, calculator: Calculator):
        self.root = root
        self.calculator = calculator
        self.history_visible = False
        self.buttons = {}
        self.font = self.__pick_font("Segoe UI", "SF Pro Display",
                                     "Helvetica Neue", "Arial", "DejaVu Sans")
        self.symbol_font = self.__pick_font("Segoe UI Symbol", "Apple Symbols",
                                            self.font)
        root.title("Calculator")
        root.geometry("380x660")
        root.minsize(340, 580)
        root.configure(bg=self.WINDOW)
        root.grid_rowconfigure(0, weight=1)
        root.grid_columnconfigure(0, weight=1)
        self.frame = tk.Frame(root, bg=self.WINDOW)
        self.frame.grid(sticky="nsew", padx=self.PAD, pady=self.PAD)
        self.frame.grid_columnconfigure(0, weight=1)
        self.frame.grid_rowconfigure(2, weight=1)
        self.__build_header()
        self.__build_keypad()
        self.__build_history()
        root.bind("<Key>", self.on_key)
        self.refresh()

    def __pick_font(self, *names: str) -> str:
        """First font family that exists on this computer."""
        families = set(tkfont.families(self.root))
        return next((name for name in names if name in families),
                    "TkDefaultFont")

    # ---------- layout ----------
    def __build_header(self):
        header = tk.Frame(self.frame, bg=self.WINDOW)
        header.grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 12))
        tk.Label(header, text="Calculator", bg=self.WINDOW, fg=self.MUTED,
                 font=(self.font, 13, "bold")).pack(side="left")
        self.history_button = RoundButton(
            header, "History", self.toggle_history, colors=self.STYLES["op"],
            font=(self.font, 12, "bold"), surface=self.WINDOW, icon=clock_icon,
            radius=19, width=132, height=40)
        self.history_button.pack(side="right")
        self.display = Display(
            self.frame, surface=self.WINDOW, card=self.CARD,
            text_color=self.TEXT, muted_color=self.MUTED,
            error_color=self.ERROR, family=self.font)
        self.display.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 12))

    def __build_keypad(self):
        self.keypad = tk.Frame(self.frame, bg=self.WINDOW)
        self.keypad.grid(row=2, column=0, sticky="nsew")
        for key, row, column, span, style in self.BUTTONS:
            family = self.symbol_font if key in self.SYMBOLS else self.font
            size = self.FONT_SIZES[style] + (4 if key == "^" else 0)
            weight = "bold" if style in ("fn", "clear", "equals") else "normal"
            button = RoundButton(
                self.keypad, self.LABELS.get(key, key),
                lambda k=key: self.on_press(k), colors=self.STYLES[style],
                font=(family, size, weight), surface=self.WINDOW)
            button.grid(row=row, column=column, columnspan=span,
                        sticky="nsew", padx=4, pady=4)
            self.buttons[key] = button
        for row in range(6):
            self.keypad.grid_rowconfigure(row, weight=1, uniform="row")
        for column in range(4):
            self.keypad.grid_columnconfigure(column, weight=1, uniform="col")

    def __build_history(self):
        self.history_frame = tk.Frame(self.frame, bg=self.WINDOW)
        self.history_frame.grid(row=2, column=0, sticky="nsew", padx=4)
        self.history_frame.grid_remove()                    # hidden at start
        self.history_frame.grid_rowconfigure(0, weight=1)
        self.history_frame.grid_columnconfigure(0, weight=1)
        self.history_text = tk.Text(
            self.history_frame, bg=self.CARD, fg=self.TEXT, relief="flat",
            borderwidth=0, highlightthickness=0, padx=18, pady=10,
            wrap="word", cursor="arrow", state="disabled", takefocus=0,
            selectbackground=self.CARD, selectforeground=self.TEXT)
        self.history_text.grid(row=0, column=0, sticky="nsew")
        self.history_text.tag_configure(
            "expression", font=(self.font, 12), foreground=self.MUTED,
            justify="right", spacing1=14)
        self.history_text.tag_configure(
            "result", font=(self.font, 22), foreground=self.TEXT,
            justify="right", spacing3=6)
        self.history_text.tag_configure(
            "empty", font=(self.font, 14), foreground=self.MUTED,
            justify="center", spacing1=120)
        RoundButton(
            self.history_frame, "Clear history", self.clear_history,
            colors=self.STYLES["clear"], font=(self.font, 13, "bold"),
            surface=self.WINDOW, height=46
        ).grid(row=1, column=0, sticky="ew", pady=(12, 4))

    # ---------- history panel ----------
    def toggle_history(self):
        if self.history_visible:
            self.__show_keypad()
        else:
            self.__fill_history()
            self.keypad.grid_remove()
            self.history_frame.grid()
            self.history_button.set_label("Keypad", keypad_icon)
            self.history_visible = True

    def __show_keypad(self):
        self.history_frame.grid_remove()
        self.keypad.grid()
        self.history_button.set_label("History", clock_icon)
        self.history_visible = False

    def __fill_history(self):
        text = self.history_text
        text.config(state="normal")
        text.delete("1.0", tk.END)
        entries = self.calculator.history
        if not entries:
            text.insert(tk.END, "No calculations yet", "empty")
        for index, (expression, result) in enumerate(entries):
            tag = f"item{index}"            # one tag per item: hover + click
            text.insert(tk.END, expression + "\n", ("expression", tag))
            text.insert(tk.END, result + "\n", ("result", tag))
            text.tag_configure(tag, foreground="")
            text.tag_bind(tag, "<Enter>",
                          lambda event, t=tag: self.__hover(t, True))
            text.tag_bind(tag, "<Leave>",
                          lambda event, t=tag: self.__hover(t, False))
            text.tag_bind(tag, "<Button-1>",
                          lambda event, i=index: self.on_history_pick(i))
        text.config(state="disabled")

    def __hover(self, tag: str, inside: bool):
        self.history_text.tag_configure(tag, foreground=self.ORANGE if inside
                                        else "")
        self.history_text.config(cursor="hand2" if inside else "arrow")

    def clear_history(self):
        self.calculator.clear_history()
        self.__fill_history()

    def on_history_pick(self, index: int):
        self.calculator.recall(index)               # reuse that result
        self.history_text.config(cursor="arrow")
        self.__show_keypad()
        self.refresh()

    # ---------- event handlers ----------
    def on_press(self, key: str):
        if key.isdigit():
            self.calculator.input_digit(key)
        elif key == ".":
            self.calculator.input_decimal()
        elif key in self.OPERATORS:
            self.calculator.input_operator(key)
        elif key == "√":
            self.calculator.square_root()
        elif key == "%":
            self.calculator.percent()
        elif key == "±":
            self.calculator.negate()
        elif key == "=":
            self.calculator.calculate()
        elif key == "C":
            self.calculator.clear()
        elif key == "⌫":
            self.calculator.backspace()
        self.refresh()

    def on_key(self, event):
        if event.char in ("h", "H"):
            self.toggle_history()
            return
        key = self.KEYS.get(event.char, event.char)
        if key in self.buttons:
            if self.history_visible:
                self.__show_keypad()
            self.buttons[key].flash()
            self.on_press(key)

    def refresh(self):
        self.display.show(self.calculator.display, self.calculator.expression,
                          self.calculator.has_error)
